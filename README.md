# solana链上程序开发

学习第一个solana程序开发。

## 编译

```
cargo build-sbf
```

## 启动本地节点

```shell
solana-test-validator
```

## 部署

```shell
uv run main.py deploy
```

## 调用写数据


```shell
uv run main.py save $addr $data
```

注：> addr就是部署的程序地址，部署的最后会输出到终端，data就是你想写的数据。

## 读取数据

```shell
uv run main.py load $addr
```