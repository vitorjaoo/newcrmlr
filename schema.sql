-- ============================================================
-- SISTEMA COMANDO B2B — MÓVEIS & FERRAGENS
-- Schema PostgreSQL / Supabase  v2.0
-- ============================================================

-- ──────────────────────────────────────────────
-- EXTENSÕES
-- ──────────────────────────────────────────────
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";   -- busca fuzzy


-- ──────────────────────────────────────────────
-- ENUMS
-- ──────────────────────────────────────────────
CREATE TYPE status_pedido AS ENUM (
    'Aguardando Faturamento',
    'Faturado',
    'Em Trânsito',
    'Entregue',
    'Cancelado',
    'Devolvido'
);

CREATE TYPE categoria_produto AS ENUM (
    'Corrediças',
    'Dobradiças',
    'Puxadores',
    'Parafusos',
    'Perfis',
    'Acessórios Gerais',
    'MDF/Painéis',
    'Ferragens Estruturais'
);


-- ──────────────────────────────────────────────
-- TABELA: fabricas (representadas)
-- ──────────────────────────────────────────────
CREATE TABLE fabricas (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    nome            TEXT NOT NULL,
    cidade          TEXT,
    uf              CHAR(2),
    sla_faturamento INT NOT NULL DEFAULT 2,   -- dias úteis esperados para faturar
    sla_entrega     INT NOT NULL DEFAULT 7,   -- dias corridos esperados para entrega
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

COMMENT ON COLUMN fabricas.sla_faturamento IS 'SLA contratual de faturamento em dias úteis';
COMMENT ON COLUMN fabricas.sla_entrega      IS 'SLA contratual de entrega em dias corridos';


-- ──────────────────────────────────────────────
-- TABELA: transportadoras
-- ──────────────────────────────────────────────
CREATE TABLE transportadoras (
    id         UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    nome       TEXT NOT NULL,
    modalidade TEXT DEFAULT 'Rodoviário',
    created_at TIMESTAMPTZ DEFAULT NOW()
);


-- ──────────────────────────────────────────────
-- TABELA: clientes
-- ──────────────────────────────────────────────
CREATE TABLE clientes (
    id                   UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    cnpj                 CHAR(14) UNIQUE NOT NULL,
    razao_social         TEXT NOT NULL,
    nome_fantasia        TEXT,
    cidade               TEXT,
    uf                   CHAR(2),
    segmento             TEXT DEFAULT 'Marcenaria',
    ciclo_medio_compra   INT  NOT NULL DEFAULT 30,  -- dias entre compras
    limite_credito       NUMERIC(12,2) DEFAULT 0,
    saldo_devedor        NUMERIC(12,2) DEFAULT 0,
    status_financeiro    TEXT DEFAULT 'Regular'     -- Regular | Bloqueado | Atenção
                         CHECK (status_financeiro IN ('Regular','Bloqueado','Atenção')),
    created_at           TIMESTAMPTZ DEFAULT NOW(),
    updated_at           TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_clientes_cnpj       ON clientes USING btree(cnpj);
CREATE INDEX idx_clientes_razao_trgm ON clientes USING gin(razao_social gin_trgm_ops);


-- ──────────────────────────────────────────────
-- TABELA: produtos
-- ──────────────────────────────────────────────
CREATE TABLE produtos (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    codigo      TEXT UNIQUE NOT NULL,
    descricao   TEXT NOT NULL,
    categoria   categoria_produto NOT NULL,
    fabrica_id  UUID REFERENCES fabricas(id),
    preco_tabela NUMERIC(10,2) DEFAULT 0,
    created_at  TIMESTAMPTZ DEFAULT NOW()
);


-- ──────────────────────────────────────────────
-- TABELA: pedidos
-- ──────────────────────────────────────────────
CREATE TABLE pedidos (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    numero_pedido       TEXT UNIQUE NOT NULL,
    cliente_id          UUID NOT NULL REFERENCES clientes(id),
    fabrica_id          UUID NOT NULL REFERENCES fabricas(id),
    transportadora_id   UUID REFERENCES transportadoras(id),

    data_pedido         DATE NOT NULL DEFAULT CURRENT_DATE,
    data_faturamento    DATE,
    data_expedicao      DATE,
    data_entrega        DATE,
    data_prev_entrega   DATE,   -- previsão calculada

    valor_total         NUMERIC(12,2) NOT NULL DEFAULT 0,
    comissao_pct        NUMERIC(5,2)  DEFAULT 5.0,
    valor_comissao      NUMERIC(12,2) GENERATED ALWAYS AS
                            (valor_total * comissao_pct / 100) STORED,

    status              status_pedido NOT NULL DEFAULT 'Aguardando Faturamento',
    observacoes         TEXT,

    -- Colunas calculadas (atualizadas via trigger)
    dias_para_faturar   INT  GENERATED ALWAYS AS (
                            CASE
                                WHEN data_faturamento IS NOT NULL
                                THEN (data_faturamento - data_pedido)
                                ELSE (CURRENT_DATE - data_pedido)
                            END
                        ) STORED,

    dias_de_transporte  INT  GENERATED ALWAYS AS (
                            CASE
                                WHEN data_entrega IS NOT NULL AND data_expedicao IS NOT NULL
                                THEN (data_entrega - data_expedicao)
                                WHEN data_expedicao IS NOT NULL
                                THEN (CURRENT_DATE - data_expedicao)
                                ELSE NULL
                            END
                        ) STORED,

    created_at          TIMESTAMPTZ DEFAULT NOW(),
    updated_at          TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_pedidos_cliente   ON pedidos(cliente_id);
CREATE INDEX idx_pedidos_fabrica   ON pedidos(fabrica_id);
CREATE INDEX idx_pedidos_status    ON pedidos(status);
CREATE INDEX idx_pedidos_data      ON pedidos(data_pedido DESC);


-- ──────────────────────────────────────────────
-- TABELA: itens_pedido
-- ──────────────────────────────────────────────
CREATE TABLE itens_pedido (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    pedido_id   UUID NOT NULL REFERENCES pedidos(id) ON DELETE CASCADE,
    produto_id  UUID NOT NULL REFERENCES produtos(id),
    quantidade  NUMERIC(10,3) NOT NULL,
    preco_unit  NUMERIC(10,2) NOT NULL,
    desconto    NUMERIC(5,2)  DEFAULT 0,
    subtotal    NUMERIC(12,2) GENERATED ALWAYS AS
                    (quantidade * preco_unit * (1 - desconto/100)) STORED
);

CREATE INDEX idx_itens_pedido_id ON itens_pedido(pedido_id);


-- ──────────────────────────────────────────────
-- VIEW: v_logistica_ativa  (Módulo 1)
-- ──────────────────────────────────────────────
CREATE OR REPLACE VIEW v_logistica_ativa AS
SELECT
    p.numero_pedido,
    c.razao_social                              AS cliente,
    c.cnpj,
    c.cidade                                    AS cidade_cliente,
    c.uf                                        AS uf_cliente,
    f.nome                                      AS fabrica,
    f.sla_faturamento,
    t.nome                                      AS transportadora,
    p.data_pedido,
    p.data_faturamento,
    p.data_expedicao,
    p.data_entrega,
    p.data_prev_entrega,
    p.valor_total,
    p.valor_comissao,
    p.status,
    p.dias_para_faturar,
    p.dias_de_transporte,

    -- SLA flag: TRUE = dentro do prazo de faturamento
    CASE
        WHEN p.data_faturamento IS NULL
             AND (CURRENT_DATE - p.data_pedido) > f.sla_faturamento
        THEN FALSE
        ELSE TRUE
    END                                         AS faturamento_no_prazo,

    -- Atraso de entrega
    CASE
        WHEN p.data_prev_entrega IS NOT NULL
             AND p.data_entrega IS NULL
             AND CURRENT_DATE > p.data_prev_entrega
        THEN TRUE
        ELSE FALSE
    END                                         AS entrega_atrasada,

    p.observacoes,
    p.id                                        AS pedido_id
FROM  pedidos p
JOIN  clientes c ON c.id = p.cliente_id
JOIN  fabricas f ON f.id = p.fabrica_id
LEFT JOIN transportadoras t ON t.id = p.transportadora_id
WHERE p.status NOT IN ('Entregue','Cancelado','Devolvido');


-- ──────────────────────────────────────────────
-- VIEW: v_churn_alerta  (Módulo 2 — Recorrência)
-- ──────────────────────────────────────────────
CREATE OR REPLACE VIEW v_churn_alerta AS
WITH ultima_compra AS (
    SELECT
        p.cliente_id,
        MAX(p.data_pedido)               AS ultima_data_pedido,
        COUNT(*)                         AS total_pedidos,
        SUM(p.valor_total)               AS volume_total,
        AVG(p.valor_total)               AS ticket_medio
    FROM pedidos p
    WHERE p.status <> 'Cancelado'
    GROUP BY p.cliente_id
)
SELECT
    c.id,
    c.cnpj,
    c.razao_social,
    c.ciclo_medio_compra,
    c.status_financeiro,
    u.ultima_data_pedido,
    u.total_pedidos,
    u.volume_total,
    u.ticket_medio,
    (CURRENT_DATE - u.ultima_data_pedido)               AS dias_sem_compra,
    ROUND(
        (CURRENT_DATE - u.ultima_data_pedido)::NUMERIC
        / NULLIF(c.ciclo_medio_compra, 0) * 100, 1
    )                                                   AS pct_ciclo_consumido,
    CASE
        WHEN (CURRENT_DATE - u.ultima_data_pedido) > c.ciclo_medio_compra * 2
        THEN 'CRÍTICO'
        WHEN (CURRENT_DATE - u.ultima_data_pedido) > c.ciclo_medio_compra
        THEN 'ALERTA'
        ELSE 'OK'
    END                                                 AS risco_churn
FROM clientes c
LEFT JOIN ultima_compra u ON u.cliente_id = c.id
ORDER BY dias_sem_compra DESC NULLS FIRST;


-- ──────────────────────────────────────────────
-- VIEW: v_mix_ausente  (Módulo 2 — Sugestão de Mix)
-- ──────────────────────────────────────────────
CREATE OR REPLACE VIEW v_mix_ausente AS
WITH categorias_compradas AS (
    SELECT DISTINCT
        p.cliente_id,
        pr.categoria
    FROM itens_pedido ip
    JOIN pedidos p  ON p.id = ip.pedido_id
    JOIN produtos pr ON pr.id = ip.produto_id
    WHERE p.status <> 'Cancelado'
),
regras_mix AS (
    -- Corredicas → sugerir Dobradicas e Puxadores
    SELECT 'Corrediças'::categoria_produto AS tem, 'Dobradiças'::categoria_produto AS falta
    UNION ALL
    SELECT 'Corrediças', 'Puxadores'
    UNION ALL
    SELECT 'Dobradiças', 'Puxadores'
    UNION ALL
    SELECT 'MDF/Painéis', 'Ferragens Estruturais'
    UNION ALL
    SELECT 'MDF/Painéis', 'Parafusos'
)
SELECT
    c.cnpj,
    c.razao_social,
    cc.categoria                        AS categoria_comprada,
    r.falta                             AS categoria_sugerida
FROM categorias_compradas cc
JOIN regras_mix r ON r.tem = cc.categoria
JOIN clientes c   ON c.id = cc.cliente_id
WHERE NOT EXISTS (
    SELECT 1 FROM categorias_compradas cc2
    WHERE cc2.cliente_id = cc.cliente_id
      AND cc2.categoria  = r.falta
);


-- ──────────────────────────────────────────────
-- VIEW: v_performance_fabrica  (Módulo 3)
-- ──────────────────────────────────────────────
CREATE OR REPLACE VIEW v_performance_fabrica AS
SELECT
    f.nome                              AS fabrica,
    f.sla_faturamento,
    COUNT(p.id)                         AS total_pedidos,
    ROUND(AVG(p.dias_para_faturar),1)   AS media_dias_faturamento,
    ROUND(
        SUM(CASE WHEN p.dias_para_faturar <= 2 THEN 1 ELSE 0 END)::NUMERIC
        / NULLIF(COUNT(p.id),0) * 100, 1
    )                                   AS pct_dentro_48h,
    ROUND(SUM(p.valor_total),2)         AS volume_total,
    ROUND(AVG(p.valor_total),2)         AS ticket_medio
FROM pedidos p
JOIN fabricas f ON f.id = p.fabrica_id
WHERE p.status <> 'Cancelado'
GROUP BY f.id, f.nome, f.sla_faturamento;


-- ──────────────────────────────────────────────
-- VIEW: v_performance_transportadora (Módulo 3)
-- ──────────────────────────────────────────────
CREATE OR REPLACE VIEW v_performance_transportadora AS
SELECT
    t.nome                              AS transportadora,
    COUNT(p.id)                         AS total_entregas,
    ROUND(AVG(p.dias_de_transporte),1)  AS media_dias_transporte,
    ROUND(
        SUM(CASE WHEN p.data_entrega <= p.data_prev_entrega THEN 1 ELSE 0 END)::NUMERIC
        / NULLIF(COUNT(CASE WHEN p.data_entrega IS NOT NULL THEN 1 END),0) * 100, 1
    )                                   AS pct_no_prazo
FROM pedidos p
JOIN transportadoras t ON t.id = p.transportadora_id
WHERE p.status <> 'Cancelado'
GROUP BY t.id, t.nome;


-- ──────────────────────────────────────────────
-- TRIGGER: atualiza updated_at automaticamente
-- ──────────────────────────────────────────────
CREATE OR REPLACE FUNCTION set_updated_at()
RETURNS TRIGGER LANGUAGE plpgsql AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_clientes_updated BEFORE UPDATE ON clientes
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_pedidos_updated BEFORE UPDATE ON pedidos
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();


-- ──────────────────────────────────────────────
-- ROW LEVEL SECURITY (Supabase)
-- ──────────────────────────────────────────────
ALTER TABLE clientes        ENABLE ROW LEVEL SECURITY;
ALTER TABLE pedidos         ENABLE ROW LEVEL SECURITY;
ALTER TABLE fabricas        ENABLE ROW LEVEL SECURITY;
ALTER TABLE transportadoras ENABLE ROW LEVEL SECURITY;
ALTER TABLE produtos        ENABLE ROW LEVEL SECURITY;
ALTER TABLE itens_pedido    ENABLE ROW LEVEL SECURITY;

-- Política básica: acesso autenticado lê tudo
-- (Ajuste conforme roles da sua org)
CREATE POLICY "Autenticados leem" ON clientes
    FOR SELECT TO authenticated USING (true);
CREATE POLICY "Autenticados leem" ON pedidos
    FOR SELECT TO authenticated USING (true);
CREATE POLICY "Autenticados inserem pedidos" ON pedidos
    FOR INSERT TO authenticated WITH CHECK (true);
CREATE POLICY "Autenticados atualizam pedidos" ON pedidos
    FOR UPDATE TO authenticated USING (true);


-- ──────────────────────────────────────────────
-- DADOS INICIAIS: Fábricas & Transportadoras
-- ──────────────────────────────────────────────
INSERT INTO fabricas (nome, cidade, uf, sla_faturamento, sla_entrega) VALUES
    ('Grass Brasil',      'Curitiba',       'PR', 2, 7),
    ('Häfele',            'São Paulo',      'SP', 1, 5),
    ('Hettich',           'Joinville',      'SC', 2, 8),
    ('Blum',              'Campo Largo',    'PR', 1, 6),
    ('King Slide',        'Guarulhos',      'SP', 3, 10),
    ('Accuride',          'São Paulo',      'SP', 2, 7),
    ('Sugatsune',         'São Paulo',      'SP', 3, 12),
    ('Papaiz',            'Diadema',        'SP', 2, 6);

INSERT INTO transportadoras (nome, modalidade) VALUES
    ('Rodonaves',  'Rodoviário'),
    ('TNT Mercúrio','Rodoviário'),
    ('Jamef',      'Rodoviário'),
    ('Correios',   'Postal'),
    ('Braspress',  'Rodoviário'),
    ('Log-In',     'Multimodal');

-- FIM DO SCRIPT
