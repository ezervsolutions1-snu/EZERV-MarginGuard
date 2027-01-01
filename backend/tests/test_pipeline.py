import io, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1]))
from app import app

CASES = {
    "long": "invoice,item,quantity\n101,Bread,2\n101,Milk,1\n101,Eggs,3\n102,Bread,1\n102,Butter,2\n",
    "wide": "Order,Product 1,Product 2,Product 3\n101,Bread,Milk,Eggs\n102,Bread,Butter,\n103,Milk,Eggs,Butter\n",
    "unfamiliar": "ref_code,city,what_was_bought,paid\nA01,Chennai,Bread,40\nA01,Chennai,Milk,30\nA02,Chennai,Bread,40\nA02,Chennai,Jam,90\nA03,Madurai,Milk,30\nA03,Madurai,Bread,40\n",
    "dirty": "order_id,product_name\n1,Bread\n1,Bread\n1,milk\n,Eggs\n2,\n2,Milk\n2,Bread\n",
}


class PipelineTest(unittest.TestCase):
    def run_csv(self, text):
        c = app.test_client()
        up = c.post("/api/upload", data={"file": (io.BytesIO(text.encode()), "t.csv")})
        return c, up.json["id"], c.post("/api/analyze", json={"id": up.json["id"], "support": 0.3})

    def test_formats(self):
        expected = {"long": (2, 4), "wide": (3, 4), "unfamiliar": (3, 3), "dirty": (2, 2)}
        for name, (txns, products) in expected.items():
            with self.subTest(name):
                c, uid, res = self.run_csv(CASES[name])
                self.assertEqual(res.status_code, 200, res.json)
                s = res.json["summary"]
                self.assertEqual((s["transactions"], s["unique_products"]), (txns, products), s)
                self.assertTrue(res.json["association-rules"])
                self.assertEqual(c.get(f"/api/export/association-rules?id={uid}").status_code, 200)

    def test_rule_metrics(self):
        rules = self.run_csv(CASES["wide"])[2].json["association-rules"]
        r = next(r for r in rules if r["antecedents"] == "Milk" and r["consequents"] == "Eggs")
        self.assertEqual((r["confidence"], r["lift"]), (1.0, 1.5))

    def test_not_transactions(self):
        res = self.run_csv("name,age,salary\nAsha,21,100\nRavi,22,200\nMeena,21,300\n")[2]
        self.assertEqual(res.status_code, 422)


if __name__ == "__main__":
    unittest.main()
