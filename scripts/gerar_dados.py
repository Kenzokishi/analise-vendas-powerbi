"""Gera a base fictícia da Distribuidora Madeira-Mamoré (materiais de construção, Rondônia).

Modelo em estrela: fVendas (itens de pedido) + dimensões de calendário, produto,
cliente, loja e vendedor. Tudo é inventado e reprodutível (semente fixa).

    python scripts/gerar_dados.py      # grava os CSVs em data/
"""
from __future__ import annotations

import csv
import datetime as dt
import random
from pathlib import Path

SEED = 20260126
INICIO, FIM = dt.date(2024, 1, 1), dt.date(2025, 12, 31)
OUT = Path(__file__).resolve().parent.parent / "data"
rng = random.Random(SEED)

MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
DIAS = ["seg", "ter", "qua", "qui", "sex", "sáb", "dom"]

# Construção civil na Amazônia acompanha o clima: obra para na chuva (nov–abr) e acelera na seca (mai–out).
SAZONAL = {1: 0.72, 2: 0.70, 3: 0.78, 4: 0.88, 5: 1.02, 6: 1.15, 7: 1.24, 8: 1.28, 9: 1.22, 10: 1.10, 11: 0.92, 12: 0.80}


def estacao(mes: int) -> str:
    return "Seca" if 5 <= mes <= 10 else "Chuvosa"


# ------------------------------------------------------------------ lojas
LOJAS = [
    # id, nome, cidade, região, peso de movimento, inauguração
    (1, "Porto Velho Centro", "Porto Velho", "Norte", 1.45, "2015-03-02"),
    (2, "Porto Velho Zona Leste", "Porto Velho", "Norte", 1.10, "2019-08-05"),
    (3, "Ariquemes", "Ariquemes", "Centro", 0.85, "2017-05-08"),
    (4, "Ji-Paraná", "Ji-Paraná", "Centro", 0.95, "2018-02-19"),
    (5, "Cacoal", "Cacoal", "Sul", 0.70, "2020-09-14"),
    (6, "Vilhena", "Vilhena", "Sul", 0.80, "2021-04-12"),
]
# Ji-Paraná ganhou equipe e estoque novos em 2025: crescimento acima da rede.
CRESC_2025 = {1: 1.03, 2: 1.05, 3: 1.02, 4: 1.25, 5: 1.00, 6: 1.06}

# ------------------------------------------------------------------ produtos
# categoria: (margem mínima, margem máxima, itens [(nome, unidade, custo)])
CATALOGO = {
    "Cimento e argamassa": (0.12, 0.18, [
        ("Cimento CP II 50 kg", "saco", 31.5), ("Cimento CP IV 50 kg", "saco", 30.8), ("Argamassa AC-I 20 kg", "saco", 11.9),
        ("Argamassa AC-III 20 kg", "saco", 27.4), ("Cal hidratada 20 kg", "saco", 13.2), ("Rejunte flexível 1 kg", "un", 7.8),
        ("Concreto usinado fck 25", "m³", 410.0), ("Areia média lavada", "m³", 95.0), ("Brita 1", "m³", 118.0),
        ("Bloco cerâmico 9x19x29", "milheiro", 690.0), ("Bloco de concreto 14x19x39", "un", 3.1), ("Impermeabilizante 18 L", "balde", 189.0),
    ]),
    "Aço e ferragens": (0.10, 0.15, [
        ("Vergalhão CA-50 8 mm 12 m", "barra", 38.5), ("Vergalhão CA-50 10 mm 12 m", "barra", 58.9), ("Vergalhão CA-50 12,5 mm 12 m", "barra", 92.4),
        ("Vergalhão CA-60 5 mm 12 m", "barra", 15.6), ("Tela soldada Q-92", "painel", 148.0), ("Arame recozido 18 1 kg", "kg", 17.9),
        ("Prego 17x21 1 kg", "kg", 16.2), ("Estribo pronto 7x17", "un", 1.7), ("Treliça H8 6 m", "barra", 24.3),
        ("Perfil U enrijecido 3 mm 6 m", "barra", 112.0), ("Telha metálica trapezoidal 3 m", "un", 96.0), ("Parafuso telha 5/16 c/ 100", "cx", 39.0),
    ]),
    "Hidráulica": (0.30, 0.38, [
        ("Tubo PVC soldável 25 mm 6 m", "barra", 22.8), ("Tubo PVC esgoto 100 mm 6 m", "barra", 54.9), ("Joelho PVC 25 mm 90°", "un", 1.1),
        ("Registro de gaveta 3/4", "un", 39.5), ("Caixa d'água polietileno 1000 L", "un", 398.0), ("Caixa sifonada 150 mm", "un", 21.4),
        ("Torneira de jardim 1/2", "un", 18.7), ("Adesivo PVC 175 g", "un", 14.9), ("Vaso sanitário com caixa acoplada", "un", 389.0),
        ("Chuveiro elétrico 5500 W", "un", 79.0), ("Tubo PPR 25 mm 3 m", "barra", 31.2), ("Fita veda-rosca 18 mm 50 m", "un", 6.4),
    ]),
    "Elétrica": (0.32, 0.40, [
        ("Cabo flexível 2,5 mm 100 m", "rolo", 228.0), ("Cabo flexível 4 mm 100 m", "rolo", 362.0), ("Cabo flexível 6 mm 100 m", "rolo", 541.0),
        ("Disjuntor bipolar 32 A", "un", 41.0), ("Disjuntor monopolar 20 A", "un", 14.5), ("Quadro de distribuição 12 disjuntores", "un", 68.0),
        ("Eletroduto corrugado 25 mm 50 m", "rolo", 49.0), ("Tomada 2P+T 10 A", "un", 9.9), ("Interruptor simples", "un", 8.4),
        ("Lâmpada LED 12 W", "un", 7.2), ("Refletor LED 100 W", "un", 79.0), ("Caixa de luz 4x2", "un", 1.6),
    ]),
    "Tintas": (0.28, 0.35, [
        ("Tinta acrílica fosca 18 L branca", "lata", 268.0), ("Tinta acrílica semibrilho 18 L", "lata", 349.0), ("Tinta látex PVA 18 L", "lata", 159.0),
        ("Massa corrida 25 kg", "balde", 79.0), ("Selador acrílico 18 L", "lata", 139.0), ("Esmalte sintético 3,6 L", "galão", 96.0),
        ("Textura acrílica 25 kg", "balde", 112.0), ("Rolo de lã 23 cm", "un", 24.5), ("Fundo preparador 3,6 L", "galão", 61.0),
        ("Thinner 5 L", "galão", 72.0), ("Lixa d'água 220", "un", 2.1), ("Fita crepe 48 mm 50 m", "un", 12.3),
    ]),
    "Pisos e revestimentos": (0.25, 0.32, [
        ("Porcelanato 60x60 acetinado", "m²", 52.0), ("Porcelanato 90x90 polido", "m²", 98.0), ("Piso cerâmico 45x45", "m²", 24.5),
        ("Revestimento 32x57 branco", "m²", 31.0), ("Piso vinílico click", "m²", 69.0), ("Rodapé poliestireno 10 cm", "barra", 27.0),
        ("Pastilha de vidro 30x30", "placa", 19.5), ("Soleira granito 15 cm", "m", 38.0), ("Espaçador nivelador c/ 100", "pct", 21.0),
        ("Porcelanato madeira 20x120", "m²", 74.0), ("Revestimento 3D 50x50", "m²", 59.0), ("Piso externo antiderrapante 50x50", "m²", 36.0),
    ]),
    "Ferramentas": (0.35, 0.45, [
        ("Furadeira de impacto 650 W", "un", 189.0), ("Esmerilhadeira 4 1/2 820 W", "un", 199.0), ("Serra mármore 1300 W", "un", 289.0),
        ("Carrinho de mão 60 L", "un", 179.0), ("Pá de bico", "un", 39.0), ("Colher de pedreiro 8", "un", 19.0),
        ("Nível de alumínio 60 cm", "un", 34.0), ("Trena 5 m", "un", 17.5), ("Betoneira 400 L", "un", 2690.0),
        ("Martelo unha 27 mm", "un", 29.0), ("Escada alumínio 7 degraus", "un", 259.0), ("Kit brocas aço rápido 13 pç", "kit", 45.0),
    ]),
    "Madeira": (0.18, 0.25, [
        ("Tábua de pinus 30 cm 3 m", "un", 28.0), ("Caibro 5x6 3 m", "un", 21.5), ("Viga 6x12 3 m", "un", 62.0),
        ("Compensado resinado 18 mm", "chapa", 119.0), ("Ripa 1,5x5 3 m", "un", 6.2), ("Pontalete eucalipto 3 m", "un", 14.0),
        ("Porta de madeira 80x210", "un", 289.0), ("Batente de madeira 14 cm", "jogo", 119.0), ("Janela de madeira 100x120", "un", 449.0),
        ("Telha cerâmica colonial", "milheiro", 1290.0), ("Tábua de cedrinho 20 cm 3 m", "un", 34.0), ("Forro PVC 20 cm", "m²", 17.5),
    ]),
}

produtos = []
pid = 0
for cat, (mmin, mmax, itens) in CATALOGO.items():
    for nome, un, custo in itens:
        pid += 1
        margem = rng.uniform(mmin, mmax)
        preco = round(custo / (1 - margem), 2)
        produtos.append({"ProdutoID": pid, "Produto": nome, "Categoria": cat, "Unidade": un,
                         "CustoUnit": custo, "PrecoLista": preco})
POR_CAT: dict[str, list[dict]] = {}
for p in produtos:
    POR_CAT.setdefault(p["Categoria"], []).append(p)

# Quantidade típica por unidade de venda (pessoa física; segmentos grandes multiplicam)
QTD_BASE = {"saco": (2, 20), "un": (1, 6), "m³": (1, 4), "milheiro": (1, 2), "balde": (1, 4), "barra": (2, 25),
            "painel": (1, 8), "kg": (1, 10), "cx": (1, 3), "rolo": (1, 2), "lata": (1, 4), "galão": (1, 4),
            "m²": (8, 60), "placa": (4, 30), "m": (2, 10), "pct": (1, 4), "kit": (1, 2), "chapa": (1, 10), "jogo": (1, 3)}

# ------------------------------------------------------------------ clientes
SEGMENTOS = {
    # peso na base, peso de pedidos por cliente, multiplicador de quantidade, preferências de categoria, desconto base
    "Pessoa física": (0.72, 1.0, 1.0, {"Tintas": 1.4, "Pisos e revestimentos": 1.3, "Hidráulica": 1.3, "Elétrica": 1.2, "Ferramentas": 1.2}, 0.00),
    "Construtora": (0.13, 4.5, 4.0, {"Cimento e argamassa": 2.2, "Aço e ferragens": 2.4, "Madeira": 1.5}, 0.06),
    "Revenda": (0.10, 3.0, 3.0, {"Hidráulica": 1.6, "Elétrica": 1.6, "Ferramentas": 1.4}, 0.08),
    "Órgão público": (0.05, 0.9, 5.0, {"Cimento e argamassa": 1.8, "Aço e ferragens": 1.6, "Hidráulica": 1.4, "Tintas": 1.3}, 0.10),
}
CIDADE_DA_LOJA = {l[0]: l[2] for l in LOJAS}
clientes = []
for cid in range(1, 1801):
    seg = rng.choices(list(SEGMENTOS), [v[0] for v in SEGMENTOS.values()])[0]
    loja = rng.choices([l[0] for l in LOJAS], [l[4] for l in LOJAS])[0]
    prefixo = {"Pessoa física": "Cliente", "Construtora": "Construtora", "Revenda": "Revenda", "Órgão público": "Prefeitura/Órgão"}[seg]
    cadastro = INICIO - dt.timedelta(days=rng.randint(0, 2200)) if rng.random() < 0.92 else INICIO + dt.timedelta(days=rng.randint(0, 700))
    clientes.append({"ClienteID": cid, "Cliente": f"{prefixo} {cid:04d}", "Segmento": seg,
                     "Cidade": CIDADE_DA_LOJA[loja], "LojaPrincipal": loja, "DataCadastro": cadastro.isoformat(),
                     "_peso": SEGMENTOS[seg][1] * rng.paretovariate(2.4)})
CLIENTES_DA_LOJA: dict[int, list[dict]] = {}
for c in clientes:
    CLIENTES_DA_LOJA.setdefault(c["LojaPrincipal"], []).append(c)

# ------------------------------------------------------------------ vendedores
vendedores = []
vid = 0
for lj in LOJAS:
    for _ in range(3 if lj[4] < 1.0 else 4):
        vid += 1
        vendedores.append({"VendedorID": vid, "Vendedor": f"Vendedor {vid:02d}", "LojaID": lj[0]})
VEND_DA_LOJA: dict[int, list[dict]] = {}
for v in vendedores:
    VEND_DA_LOJA.setdefault(v["LojaID"], []).append(v)

# ------------------------------------------------------------------ calendário
calendario = []
d = INICIO
while d <= FIM:
    calendario.append({"Data": d.isoformat(), "Ano": d.year, "MesNum": d.month, "Mes": MESES[d.month - 1],
                       "AnoMes": d.year * 100 + d.month, "MesAno": f"{MESES[d.month - 1]}/{d.year}",
                       "Trimestre": f"T{(d.month - 1) // 3 + 1}", "DiaSemanaNum": d.isoweekday(),
                       "DiaSemana": DIAS[d.weekday()], "Estacao": estacao(d.month)})
    d += dt.timedelta(days=1)

# ------------------------------------------------------------------ vendas
vendas = []
pedido = 0
PEDIDOS_DIA = 7.5  # por loja de peso 1, dia útil normal, sazonalidade 1
d = INICIO
while d <= FIM:
    wd = d.weekday()
    if wd == 6:  # domingo fechado
        d += dt.timedelta(days=1)
        continue
    fator_dia = 0.55 if wd == 5 else 1.0
    for lj in LOJAS:
        lid, peso = lj[0], lj[4]
        cres = CRESC_2025[lid] if d.year == 2025 else 1.0
        esperado = PEDIDOS_DIA * peso * fator_dia * SAZONAL[d.month] * cres
        n = max(0, int(rng.gauss(esperado, esperado ** 0.5)))
        base = CLIENTES_DA_LOJA[lid]
        for _ in range(n):
            cli = rng.choices(base, [c["_peso"] for c in base])[0]
            if cli["DataCadastro"] > d.isoformat():
                cli = rng.choice([c for c in base if c["Segmento"] == "Pessoa física"])
            seg = cli["Segmento"]
            _, _, mult, pref, desc_base = SEGMENTOS[seg]
            if seg == "Órgão público":
                canal = "Licitação"
            else:
                canal = rng.choices(["Balcão", "WhatsApp", "Representante"],
                                    [0.62, 0.30 if d.year == 2024 else 0.38, 0.08 if seg == "Pessoa física" else 0.30])[0]
            pedido += 1
            vend = rng.choice(VEND_DA_LOJA[lid])
            cats = list(POR_CAT)
            n_itens = min(len(produtos), max(1, int(rng.expovariate(1 / (2.0 if seg == "Pessoa física" else 3.6))) + 1))
            escolhidos = set()
            for item in range(1, n_itens + 1):
                cat = rng.choices(cats, [pref.get(c, 1.0) for c in cats])[0]
                prod = rng.choice(POR_CAT[cat])
                if prod["ProdutoID"] in escolhidos:
                    continue
                escolhidos.add(prod["ProdutoID"])
                lo, hi = QTD_BASE[prod["Unidade"]]
                qtd = max(1, round(rng.randint(lo, hi) * mult * rng.uniform(0.6, 1.4)))
                if prod["CustoUnit"] > 150 and prod["Unidade"] in ("un", "kit"):  # equipamento caro: poucas unidades
                    qtd = rng.randint(1, 2) if seg == "Pessoa física" else rng.randint(1, 4)
                # 2025: reajuste de lista de ~6% e aço com desconto agressivo para segurar construtoras
                reajuste = 1.06 if d.year == 2025 else 1.0
                preco = round(prod["PrecoLista"] * reajuste, 2)
                custo = round(prod["CustoUnit"] * (1.05 if d.year == 2025 else 1.0), 2)
                desc = desc_base + rng.uniform(0, 0.03)
                if cat == "Aço e ferragens" and d.year == 2025 and seg in ("Construtora", "Revenda"):
                    desc += 0.04
                desc = round(min(desc, 0.18), 4)
                bruto = round(preco * qtd, 2)
                desconto = round(bruto * desc, 2)
                vendas.append({"PedidoID": pedido, "Item": len(escolhidos), "Data": d.isoformat(),
                               "ClienteID": cli["ClienteID"], "ProdutoID": prod["ProdutoID"], "LojaID": lid,
                               "VendedorID": vend["VendedorID"], "Canal": canal, "Quantidade": qtd,
                               "PrecoUnit": preco, "DescontoPct": desc, "ValorBruto": bruto, "Desconto": desconto,
                               "ValorLiquido": round(bruto - desconto, 2), "CustoTotal": round(custo * qtd, 2)})
    d += dt.timedelta(days=1)


def grava(nome: str, linhas: list[dict]) -> None:
    OUT.mkdir(exist_ok=True)
    campos = [k for k in linhas[0] if not k.startswith("_")]
    with open(OUT / f"{nome}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos, extrasaction="ignore")
        w.writeheader()
        w.writerows(linhas)
    print(f"{nome}.csv: {len(linhas):,} linhas".replace(",", "."))


grava("dCalendario", calendario)
grava("dLoja", [{"LojaID": l[0], "Loja": l[1], "Cidade": l[2], "UF": "RO", "Regiao": l[3], "Inauguracao": l[5]} for l in LOJAS])
grava("dProduto", produtos)
grava("dCliente", clientes)
grava("dVendedor", vendedores)
grava("fVendas", vendas)
