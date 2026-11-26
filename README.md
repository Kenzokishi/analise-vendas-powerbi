# Análise de vendas: distribuidora de materiais de construção em Rondônia

[![Validar dados](https://github.com/Kenzokishi/analise-vendas-powerbi/actions/workflows/ci.yml/badge.svg)](https://github.com/Kenzokishi/analise-vendas-powerbi/actions/workflows/ci.yml)
![Power BI](https://img.shields.io/badge/Power_BI-PBIP-F2C811?logo=powerbi&logoColor=black)
![SQL](https://img.shields.io/badge/SQL-window_functions-336791)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)

Projeto de análise de dados de ponta a ponta: base gerada em Python, modelo em estrela, consultas SQL e relatório no Power BI com medidas DAX. O caso é uma distribuidora fictícia, a **Madeira-Mamoré**, com 6 lojas em Rondônia e dois anos de vendas (2024 e 2025).

> Os dados são fictícios. Eles foram gerados pelo script [`scripts/gerar_dados.py`](scripts/gerar_dados.py) com padrões realistas do setor: obra que para na chuva, construtoras comprando em volume, reajuste de tabela e desconto agressivo no aço. Rodar o script de novo gera exatamente a mesma base.

## O que a análise mostra

| Pergunta | Resposta |
| --- | --- |
| Quanto a empresa cresceu? | O faturamento foi de **R$ 56,2 mi para R$ 67,1 mi (+19,4%)**. Os pedidos subiram 6,7% e o ticket médio 11,8%, puxado pelo reajuste de tabela e por pedidos maiores. |
| O crescimento trouxe mais margem? | **Não.** A margem bruta ficou parada em **20,4%**, porque o desconto médio subiu de 7,2% para 8,0%. |
| Onde a margem vazou? | No **aço**. O desconto foi de 7,4% para 11,1%, e a margem da categoria caiu de **5,5% para 2,4%**. O aço responde por 16% do faturamento, mas por apenas 3% da margem bruta. |
| Existe sazonalidade? | Forte. A seca (mai–out) concentra **60,5% do faturamento**, e agosto vende mais que o dobro de fevereiro. |
| Que loja puxou o crescimento? | **Ji-Paraná (+39,5%)**. Cacoal e Vilhena cresceram só 9,7%, metade da média da rede. |
| Quem sustenta o faturamento? | **396 clientes (22% da base) fazem 80% do faturamento** (curva ABC). As construtoras são 55% da receita, com ticket de R$ 8,6 mil, contra R$ 1,7 mil da pessoa física. |
| Os canais estão mudando? | O WhatsApp passou de **23,2% para 29,5%** do faturamento, tirando espaço do balcão. |

<img src="docs/sazonalidade.svg" alt="Faturamento mensal de 2024 e 2025, com pico entre maio e outubro" width="100%">

**Recomendações:** rever a política de desconto no aço para construtoras e revendas, usando a margem por pedido como limite. Concentrar estoque e equipe de vendas de maio a outubro. Levar o modelo de Ji-Paraná para Cacoal e Vilhena. Tratar o WhatsApp como canal de venda, com meta e atendimento próprios.

## Modelo de dados

<img src="docs/modelo.svg" alt="Modelo em estrela com fVendas no centro e cinco dimensões" width="100%">

Uma tabela fato com cerca de 79 mil itens de pedido e cinco dimensões. O calendário está marcado como tabela de datas, o que permite usar inteligência de tempo no DAX (ano anterior, acumulado do ano).

## Power BI

O relatório está em [`powerbi/`](powerbi/), no formato **PBIP (Power BI Project)**. Ele é feito de arquivos de texto: o modelo semântico em TMDL e o relatório em JSON. Por isso dá para versionar no Git e revisar cada mudança num diff.

- **Visão geral:** cartões (faturamento, crescimento, margem, pedidos, ticket), faturamento mês a mês por ano, categorias, crescimento por loja e participação dos canais.
- **Margem e descontos:** margem por categoria, desconto e margem ao longo do tempo e tabela com a variação da margem em pontos percentuais.
- **Clientes:** clientes ativos, faturamento e ticket por segmento e tabela com a curva ABC.

Medidas DAX principais (todas em [`powerbi/medidas.dax`](powerbi/medidas.dax)):

```dax
Margem % = DIVIDE ( [Margem Bruta], [Faturamento] )

Faturamento AA = CALCULATE ( [Faturamento], SAMEPERIODLASTYEAR ( dCalendario[Data] ) )

Var % AA = DIVIDE ( [Faturamento] - [Faturamento AA], [Faturamento AA] )

Classe ABC =
    VAR FatCliente = [Faturamento]
    VAR Clientes = ADDCOLUMNS ( ALLSELECTED ( dCliente ), "@fat", [Faturamento] )
    VAR Acumulado = SUMX ( FILTER ( Clientes, [@fat] >= FatCliente ), [@fat] )
    VAR Pct = DIVIDE ( Acumulado, SUMX ( Clientes, [@fat] ) )
    RETURN IF ( ISBLANK ( FatCliente ), BLANK (), SWITCH ( TRUE (), Pct <= 0.8, "A", Pct <= 0.95, "B", "C" ) )
```

### Como abrir

1. Baixe o repositório e abra `powerbi/VendasMadeiraMamore.pbip` no Power BI Desktop.
2. Clique em **Atualizar**. Os CSVs são lidos direto deste repositório pelo parâmetro `UrlDados`. Para usar arquivos locais, troque o parâmetro em *Transformar dados > Gerenciar parâmetros*.
3. Opcional: aplique o tema em *Exibir > Temas > Procurar temas* usando `powerbi/tema-madeira-mamore.json`.

## SQL

Em [`sql/`](sql/) estão a criação das tabelas e seis consultas que respondem às perguntas acima, com `JOIN`, `CASE`, CTE e funções de janela para a curva ABC e para a participação dos canais. Todas foram testadas no SQLite e batem com os números do relatório.

## Testes

A cada push, o GitHub Actions confere se o gerador recria exatamente os mesmos CSVs e roda [`tests/test_dados.py`](tests/test_dados.py). O teste valida as chaves estrangeiras, a consistência dos valores (bruto − desconto = líquido), o calendário sem buracos, as consultas SQL e os números citados neste README.

## Estrutura

```
data/       CSVs do modelo em estrela
scripts/    gerador da base (Python, sem dependências externas)
sql/        modelo e consultas de análise
tests/      testes de integridade e das consultas
powerbi/    projeto PBIP, medidas DAX e tema
docs/       imagens do README
```

## Reproduzir

```bash
python scripts/gerar_dados.py   # recria os CSVs em data/
```

Autor: **Pedro Kenzo** · [LinkedIn](https://www.linkedin.com/in/pedro-kenzo-sales-kishi-bb4897213/) · [GitHub](https://github.com/Kenzokishi)
