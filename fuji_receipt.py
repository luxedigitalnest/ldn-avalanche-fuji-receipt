"""Read-only Avalanche Fuji C-Chain faucet transfer verifier."""
import argparse
import json
import re
from decimal import Decimal
from urllib.request import Request, urlopen

RPC = 'https://api.avax-test.network/ext/bc/C/rpc'
CHAIN = 43113

def rpc(method, params):
    if method not in {'eth_chainId', 'eth_getTransactionByHash', 'eth_getTransactionReceipt', 'eth_getBalance'}:
        raise ValueError('Read-only RPC method required')
    req = Request(RPC, data=json.dumps({'jsonrpc':'2.0','id':1,'method':method,'params':params}).encode(), headers={'Content-Type':'application/json'})
    with urlopen(req, timeout=15) as response:
        data = json.load(response)
    if 'error' in data:
        raise RuntimeError(str(data['error']))
    return data['result']

def verify(tx_hash, recipient, amount_wei, call=rpc):
    if not re.fullmatch(r'0x[0-9a-fA-F]{64}', tx_hash) or not re.fullmatch(r'0x[0-9a-fA-F]{40}',recipient):
        raise ValueError('Invalid transaction hash or address')
    if not isinstance(amount_wei,int) or amount_wei <= 0:
        raise ValueError('Expected positive integer wei')
    if int(call('eth_chainId',[]),16) != CHAIN:
        raise ValueError('Unexpected chain: refusing non-Fuji endpoint')
    tx=call('eth_getTransactionByHash',[tx_hash]); receipt=call('eth_getTransactionReceipt',[tx_hash])
    if not tx or not receipt:
        return {'status':'pending_or_missing','chain_id':CHAIN,'tx_hash':tx_hash}
    if str(tx.get('hash','')).lower()!=tx_hash.lower() or str(receipt.get('transactionHash','')).lower()!=tx_hash.lower():
        raise ValueError('Transaction identity mismatch')
    if tx.get('blockHash')!=receipt.get('blockHash') or not receipt.get('blockHash'):
        raise ValueError('Receipt block mismatch')
    value=int(tx['value'],16)
    return {'status':'verified' if int(receipt['status'],16)==1 and (tx.get('to') or '').lower()==recipient.lower() and value==amount_wei else 'mismatch_or_reverted','chain_id':CHAIN,'tx_hash':tx_hash,'recipient':tx.get('to'),'amount_wei':str(value),'block':int(receipt['blockNumber'],16),'current_balance_wei':str(int(call('eth_getBalance',[recipient,'latest']),16))}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tx_hash');parser.add_argument('recipient');parser.add_argument('amount_avax')
    args=parser.parse_args()
    try:
        wei=Decimal(args.amount_avax)*10**18
        if not wei.is_finite() or wei!=wei.to_integral_value(): raise ValueError('Invalid AVAX amount')
        result=verify(args.tx_hash,args.recipient,int(wei)); print(json.dumps(result,indent=2)); return 0 if result['status']=='verified' else 1
    except (ValueError,RuntimeError,OSError,ArithmeticError,KeyError) as e:
        print(json.dumps({'status':'error','message':str(e)})); return 2

if __name__=='__main__': raise SystemExit(main())
