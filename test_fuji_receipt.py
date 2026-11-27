import unittest
from fuji_receipt import verify
H='0x'+'1'*64; A='0x'+'2'*40; B='0x'+'3'*64
class Tests(unittest.TestCase):
    def run_case(self, status='0x1', value='0x5', to=A, chain='0xa869', missing=False, block=B, txhash=H):
        responses={'eth_chainId':chain,'eth_getTransactionByHash':{'hash':txhash,'to':to,'value':value,'blockHash':B},'eth_getTransactionReceipt':None if missing else {'transactionHash':H,'status':status,'blockHash':block,'blockNumber':'0x10'},'eth_getBalance':'0xa'}
        return verify(H,A,5,lambda m,p: responses[m])
    def test_success(self): self.assertEqual(self.run_case()['status'],'verified')
    def test_pending(self): self.assertEqual(self.run_case(missing=True)['status'],'pending_or_missing')
    def test_reverted(self): self.assertEqual(self.run_case(status='0x0')['status'],'mismatch_or_reverted')
    def test_wrong_recipient(self): self.assertEqual(self.run_case(to='0x'+'4'*40)['status'],'mismatch_or_reverted')
    def test_wrong_amount(self): self.assertEqual(self.run_case(value='0x4')['status'],'mismatch_or_reverted')
    def test_wrong_chain(self):
        with self.assertRaises(ValueError): self.run_case(chain='0xa86a')
    def test_wrong_hash(self):
        with self.assertRaises(ValueError): self.run_case(txhash='0x'+'4'*64)
    def test_wrong_block(self):
        with self.assertRaises(ValueError): self.run_case(block='0x'+'5'*64)
    def test_invalid_address(self):
        with self.assertRaises(ValueError): verify(H,'bad',5,lambda m,p:None)
    def test_invalid_amount(self):
        with self.assertRaises(ValueError): verify(H,A,0,lambda m,p:None)
if __name__=='__main__': unittest.main()
