import unittest
from services.database_service import get_data_from_report, query_sales_report

class TestDatabaseService(unittest.TestCase):
    def test_get_data_from_report(self):
        df = get_data_from_report("data/relatorio_vendas.csv")
        self.assertIsNotNone(df)
        self.assertGreater(len(df), 0)
        self.assertIn('Vendedor', df.columns)
        self.assertIn('ValorVenda', df.columns)

    def test_query_sales_report(self):
        response = query_sales_report("qual o total de vendas?")
        self.assertIn("resposta para sua pergunta", response.lower())

        response2 = query_sales_report("qual o vendedor que mais vendeu?")
        self.assertIn("resposta para sua pergunta", response2.lower())

        response3 = query_sales_report("pergunta invalida")
        self.assertIn("não entendi", response3.lower())

if __name__ == '__main__':
    unittest.main()