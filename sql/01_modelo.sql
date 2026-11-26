-- Modelo em estrela (SQL padrão; testado no SQLite e compatível com PostgreSQL/MySQL com ajustes mínimos)

CREATE TABLE dCalendario (
    Data          DATE PRIMARY KEY,
    Ano           INTEGER NOT NULL,
    MesNum        INTEGER NOT NULL,
    Mes           VARCHAR(3) NOT NULL,
    AnoMes        INTEGER NOT NULL,
    MesAno        VARCHAR(8) NOT NULL,
    Trimestre     VARCHAR(2) NOT NULL,
    DiaSemanaNum  INTEGER NOT NULL,
    DiaSemana     VARCHAR(3) NOT NULL,
    Estacao       VARCHAR(7) NOT NULL          -- Seca (mai–out) ou Chuvosa (nov–abr)
);

CREATE TABLE dLoja (
    LojaID       INTEGER PRIMARY KEY,
    Loja         VARCHAR(40) NOT NULL,
    Cidade       VARCHAR(40) NOT NULL,
    UF           CHAR(2) NOT NULL,
    Regiao       VARCHAR(10) NOT NULL,
    Inauguracao  DATE
);

CREATE TABLE dProduto (
    ProdutoID   INTEGER PRIMARY KEY,
    Produto     VARCHAR(80) NOT NULL,
    Categoria   VARCHAR(40) NOT NULL,
    Unidade     VARCHAR(10) NOT NULL,
    CustoUnit   DECIMAL(12,2) NOT NULL,
    PrecoLista  DECIMAL(12,2) NOT NULL
);

CREATE TABLE dCliente (
    ClienteID      INTEGER PRIMARY KEY,
    Cliente        VARCHAR(60) NOT NULL,
    Segmento       VARCHAR(20) NOT NULL,
    Cidade         VARCHAR(40) NOT NULL,
    LojaPrincipal  INTEGER REFERENCES dLoja (LojaID),
    DataCadastro   DATE
);

CREATE TABLE dVendedor (
    VendedorID  INTEGER PRIMARY KEY,
    Vendedor    VARCHAR(40) NOT NULL,
    LojaID      INTEGER REFERENCES dLoja (LojaID)
);

CREATE TABLE fVendas (
    PedidoID      INTEGER NOT NULL,
    Item          INTEGER NOT NULL,
    Data          DATE NOT NULL REFERENCES dCalendario (Data),
    ClienteID     INTEGER NOT NULL REFERENCES dCliente (ClienteID),
    ProdutoID     INTEGER NOT NULL REFERENCES dProduto (ProdutoID),
    LojaID        INTEGER NOT NULL REFERENCES dLoja (LojaID),
    VendedorID    INTEGER NOT NULL REFERENCES dVendedor (VendedorID),
    Canal         VARCHAR(15) NOT NULL,
    Quantidade    INTEGER NOT NULL,
    PrecoUnit     DECIMAL(12,2) NOT NULL,
    DescontoPct   DECIMAL(6,4) NOT NULL,
    ValorBruto    DECIMAL(14,2) NOT NULL,
    Desconto      DECIMAL(14,2) NOT NULL,
    ValorLiquido  DECIMAL(14,2) NOT NULL,
    CustoTotal    DECIMAL(14,2) NOT NULL,
    PRIMARY KEY (PedidoID, Item)
);
