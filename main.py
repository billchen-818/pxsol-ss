import base64
import pathlib
import pxsol
import sys


def deploy(ada: pxsol.wallet.Wallet): # deploy the address: 3eJpgpr8Btcpe113BR76D1ajNgTiPiv5zLrxQj8j836J    
    program_data = pathlib.Path("./target/deploy/pxsol_ss.so").read_bytes()
    program_pubkey = ada.program_deploy(bytearray(program_data))
    print(f"Program deployed at: {program_pubkey}")

def save(user:pxsol.wallet.Wallet, data: bytearray, addr: str) -> None:
    prog_pubkey = pxsol.core.PubKey.base58_decode(addr)
    data_pubkey, _ = prog_pubkey.derive_pda(user.pubkey.p)
    rq = pxsol.core.Requisition(prog_pubkey, [], bytearray())
    rq.account.append(pxsol.core.AccountMeta(user.pubkey, 3))
    rq.account.append(pxsol.core.AccountMeta(data_pubkey, 1))
    rq.account.append(pxsol.core.AccountMeta(pxsol.program.System.pubkey, 0))
    rq.account.append(pxsol.core.AccountMeta(pxsol.program.SysvarRent.pubkey, 0))
    rq.data = data
    tx = pxsol.core.Transaction.requisition_decode(user.pubkey, [rq])
    tx.message.recent_blockhash = pxsol.base58.decode(pxsol.rpc.get_latest_blockhash({})['blockhash'])
    tx.sign([user.prikey])
    txid = pxsol.rpc.send_transaction(base64.b64encode(tx.serialize()).decode(), {})
    pxsol.rpc.wait([txid])
    r = pxsol.rpc.get_transaction(txid, {})
    for e in r['meta']['logMessages']:
        print(e)

def load(user: pxsol.wallet.Wallet, addr: str) -> bytearray:
    prog_pubkey = pxsol.core.PubKey.base58_decode(addr)
    data_pubkey, _ = prog_pubkey.derive_pda(user.pubkey.p)
    info = pxsol.rpc.get_account_info(data_pubkey.base58(), {})
    return base64.b64decode(info['data'][0])

def main():
    pxsol.config.current.log = 1
    ada = pxsol.wallet.Wallet(pxsol.core.PriKey.int_decode(0x1))
    cmd = sys.argv[1] if len(sys.argv) > 1 else "help"

    match cmd:
        case "deploy":
            deploy(ada)
        case "save":
            if len(sys.argv) > 3:
                data = sys.argv[3].encode()
                addr = sys.argv[2]
                save(ada, data, addr)
        case "load":
            if len(sys.argv) > 2:
                addr = sys.argv[2]
                print(load(ada, addr).decode())
        case _:
            print("用法: uv run main.py [deploy|save|load]")

if __name__ == "__main__":
    main()