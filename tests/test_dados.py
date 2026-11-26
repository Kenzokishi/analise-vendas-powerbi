"""Testes da base e das consultas: rodam no CI a cada push."""
import csv
import sqlite3
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
TABELAS = ["dCalendario", "dLoja", "dProduto", "dCliente", "dVendedor", "fVendas"]


def carregar() -> sqlite3.Connection:
    db = sqlite3.connect(":memory:")
    db.executescript((RAIZ / "sql" / "01_modelo.sql").read_text(encoding="utf-8"))
    for t in TABELAS:
        with open(RAIZ / "data" / f"{t}.csv", encoding="utf-8") as f:
            linhas = list(csv.reader(f))
        cols = ",".join(linhas[0])
        marcas = ",".join("?" * len(linhas[0]))
        db.executemany(f"INSERT INTO {t} ({cols}) VALUES ({marcas})", linhas[1:])
    db.execute("PRAGMA foreign_keys = ON")
    return db


class TestModelo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = carregar()

    def test_chaves_estrangeiras_validas(self):
        for col, dim in [("ClienteID", "dCliente"), ("ProdutoID", "dProduto"), ("LojaID", "dLoja"), ("VendedorID", "dVendedor")]:
            orfas = self.db.execute(f"SELECT COUNT(*) FROM fVendas f LEFT JOIN {dim} d USING ({col}) WHERE d.{col} IS NULL").fetchone()[0]
            self.assertEqual(orfas, 0, f"fVendas.{col} sem correspondente em {dim}")
        sem_data = self.db.execute("SELECT COUNT(*) FROM fVendas f LEFT JOIN dCalendario c ON c.Data = f.Data WHERE c.Data IS NULL").fetchone()[0]
        self.assertEqual(sem_data, 0)

    def test_valores_consistentes(self):
        erro = self.db.execute("SELECT MAX(ABS(ValorBruto - Desconto - ValorLiquido)) FROM fVendas").fetchone()[0]
        self.assertLess(erro, 0.02)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM fVendas WHERE Quantidade <= 0 OR ValorLiquido <= 0").fetchone()[0], 0)

    def test_calendario_continuo(self):
        dias, ini, fim = self.db.execute("SELECT COUNT(*), MIN(Data), MAX(Data) FROM dCalendario").fetchone()
        self.assertEqual((dias, ini, fim), (731, "2024-01-01", "2025-12-31"))

    def test_consultas_rodam(self):
        sql = (RAIZ / "sql" / "02_analises.sql").read_text(encoding="utf-8")
        for consulta in [c for c in sql.split(";") if "SELECT" in c]:
            self.assertTrue(self.db.execute(consulta).fetchall())

    def test_numeros_do_readme(self):
        fat = dict(self.db.execute("SELECT c.Ano, SUM(f.ValorLiquido) FROM fVendas f JOIN dCalendario c USING (Data) GROUP BY c.Ano"))
        self.assertAlmostEqual(fat[2025] / fat[2024] - 1, 0.194, places=3)


if __name__ == "__main__":
    unittest.main()
