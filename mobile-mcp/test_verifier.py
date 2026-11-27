import unittest
from verifier import verify, compare, digest

def rule(path,op,value=...):
    r={"id":"r","path":path,"op":op}
    if value is not ...: r["value"]=value
    return r

class TestVerification(unittest.TestCase):
    def test_valid(self):
        r=verify({"total":3},[rule("/total","min",3)])
        self.assertEqual(r["status"],"PASS")
        self.assertEqual(r["passed"],1)
    def test_regression(self):
        r=compare({"id":1,"sum":3},{"id":2,"sum":3},["/id","/sum"])
        self.assertEqual(r["status"],"FAIL")
        self.assertEqual(r["passed"],1)
    def test_repair(self):
        self.assertEqual(compare({"id":1},{"id":1},["/id"])["status"],"PASS")
    def test_missing_does_not_pass_null(self):
        self.assertEqual(verify({},[rule("/a","equals",None)])["status"],"FAIL")
    def test_null_exists(self):
        self.assertEqual(verify({"a":None},[rule("/a","exists")])["status"],"PASS")
    def test_boolean_number_distinct(self):
        self.assertEqual(verify({"a":True},[rule("/a","min",1)])["status"],"FAIL")
        self.assertEqual(verify({"a":True},[rule("/a","equals",1)])["status"],"FAIL")
    def test_pointer_escape(self):
        self.assertEqual(verify({"a/b":{"~c":1}},[rule("/a~1b/~0c","equals",1)])["status"],"PASS")
    def test_bad_pointer(self):
        self.assertEqual(verify({},[rule("/bad~3","exists")])["status"],"INVALID_INPUT")
    def test_negative_index(self):
        self.assertEqual(verify([1],[rule("/-1","exists")])["status"],"FAIL")
    def test_array_length_unique(self):
        self.assertEqual(verify([1,2],[rule("","length",2)])["status"],"PASS")
        self.assertEqual(verify([{"x":1},{"x":1}],[rule("","unique")])["status"],"FAIL")
    def test_empty_rules(self):
        self.assertEqual(verify({},[])["status"],"INVALID_INPUT")
    def test_unknown_op(self):
        self.assertEqual(verify({},[rule("","eval","import os")])["status"],"INVALID_INPUT")
    def test_duplicate_id(self):
        self.assertEqual(verify({},[rule("","exists"),rule("","exists")])["status"],"INVALID_INPUT")
    def test_missing_baseline(self):
        self.assertEqual(compare({},{"x":1},["/x"])["status"],"INVALID_INPUT")
    def test_size(self):
        self.assertEqual(verify("x"*131073,[rule("","nonempty")])["status"],"INVALID_INPUT")
    def test_nonfinite(self):
        self.assertEqual(verify(float("nan"),[rule("","exists")])["status"],"INVALID_INPUT")
    def test_determinism(self):
        a=verify({"b":2,"a":1},[rule("/a","equals",1)])
        b=verify({"a":1,"b":2},[rule("/a","equals",1)])
        self.assertEqual(a,b)
        self.assertNotEqual(digest({"a":1}),digest({"a":2}))
    def test_empty_text(self):
        self.assertEqual(verify("  ",[rule("","nonempty")])["status"],"FAIL")
    def test_strict_fields(self):
        r=rule("","exists");r["extra"]=True
        self.assertEqual(verify({},[r])["status"],"INVALID_INPUT")
if __name__=="__main__": unittest.main()
