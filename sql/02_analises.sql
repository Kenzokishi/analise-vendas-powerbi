-- Perguntas de negócio respondidas em SQL. Os mesmos números aparecem no relatório do Power BI.

-- 1. Faturamento, margem, pedidos e ticket médio por ano
SELECT
    c.Ano,
    ROUND(SUM(f.ValorLiquido), 2)                                          AS faturamento,
    ROUND(100.0 * (SUM(f.ValorLiquido) - SUM(f.CustoTotal)) / SUM(f.ValorLiquido), 1) AS margem_pct,
    COUNT(DISTINCT f.PedidoID)                                             AS pedidos,
    ROUND(SUM(f.ValorLiquido) / COUNT(DISTINCT f.PedidoID), 2)             AS ticket_medio,
    ROUND(100.0 * SUM(f.Desconto) / SUM(f.ValorBruto), 1)                  AS desconto_pct
FROM fVendas f
JOIN dCalendario c ON c.Data = f.Data
GROUP BY c.Ano
ORDER BY c.Ano;

-- 2. Sazonalidade: quanto da venda cai na seca (mai–out)
SELECT
    c.Estacao,
    ROUND(SUM(f.ValorLiquido), 2)                                              AS faturamento,
    ROUND(100.0 * SUM(f.ValorLiquido) / (SELECT SUM(ValorLiquido) FROM fVendas), 1) AS participacao_pct
FROM fVendas f
JOIN dCalendario c ON c.Data = f.Data
GROUP BY c.Estacao;

-- 3. Margem e desconto por categoria, 2024 contra 2025
SELECT
    p.Categoria,
    ROUND(100.0 * SUM(CASE WHEN c.Ano = 2024 THEN f.ValorLiquido - f.CustoTotal END)
                / SUM(CASE WHEN c.Ano = 2024 THEN f.ValorLiquido END), 1)  AS margem_2024,
    ROUND(100.0 * SUM(CASE WHEN c.Ano = 2025 THEN f.ValorLiquido - f.CustoTotal END)
                / SUM(CASE WHEN c.Ano = 2025 THEN f.ValorLiquido END), 1)  AS margem_2025,
    ROUND(100.0 * SUM(CASE WHEN c.Ano = 2024 THEN f.Desconto END)
                / SUM(CASE WHEN c.Ano = 2024 THEN f.ValorBruto END), 1)    AS desconto_2024,
    ROUND(100.0 * SUM(CASE WHEN c.Ano = 2025 THEN f.Desconto END)
                / SUM(CASE WHEN c.Ano = 2025 THEN f.ValorBruto END), 1)    AS desconto_2025
FROM fVendas f
JOIN dCalendario c ON c.Data = f.Data
JOIN dProduto p    ON p.ProdutoID = f.ProdutoID
GROUP BY p.Categoria
ORDER BY margem_2025 - margem_2024;

-- 4. Crescimento por loja
SELECT
    l.Loja,
    ROUND(SUM(CASE WHEN c.Ano = 2024 THEN f.ValorLiquido END), 2) AS fat_2024,
    ROUND(SUM(CASE WHEN c.Ano = 2025 THEN f.ValorLiquido END), 2) AS fat_2025,
    ROUND(100.0 * (SUM(CASE WHEN c.Ano = 2025 THEN f.ValorLiquido END)
                 / SUM(CASE WHEN c.Ano = 2024 THEN f.ValorLiquido END) - 1), 1) AS crescimento_pct
FROM fVendas f
JOIN dCalendario c ON c.Data = f.Data
JOIN dLoja l       ON l.LojaID = f.LojaID
GROUP BY l.Loja
ORDER BY crescimento_pct DESC;

-- 5. Curva ABC de clientes (função de janela)
WITH por_cliente AS (
    SELECT ClienteID, SUM(ValorLiquido) AS fat
    FROM fVendas
    GROUP BY ClienteID
),
acumulado AS (
    SELECT
        ClienteID,
        fat,
        SUM(fat) OVER (ORDER BY fat DESC ROWS UNBOUNDED PRECEDING) / SUM(fat) OVER () AS pct_acumulado
    FROM por_cliente
)
SELECT
    CASE WHEN pct_acumulado <= 0.80 THEN 'A' WHEN pct_acumulado <= 0.95 THEN 'B' ELSE 'C' END AS classe,
    COUNT(*)                AS clientes,
    ROUND(SUM(fat), 2)      AS faturamento
FROM acumulado
GROUP BY classe
ORDER BY classe;

-- 6. Participação dos canais por ano
SELECT
    c.Ano,
    f.Canal,
    ROUND(100.0 * SUM(f.ValorLiquido)
          / SUM(SUM(f.ValorLiquido)) OVER (PARTITION BY c.Ano), 1) AS participacao_pct
FROM fVendas f
JOIN dCalendario c ON c.Data = f.Data
GROUP BY c.Ano, f.Canal
ORDER BY c.Ano, participacao_pct DESC;
