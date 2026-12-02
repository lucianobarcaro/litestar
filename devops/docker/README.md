# Docker

Três containers em uma rede própria:

| Container          | Imagem                         | Função                             |
| ------------------ | ------------------------------ | ---------------------------------- |
| `exemplo-cache`    | `luciano/general:cache-latest` | Redis (DragonflyDB), com senha     |
| `exemplo-api`      | `exemplo-api`                  | `uvicorn init:app`, na porta 8000  |
| `exemplo-worker`   | `exemplo-worker`               | `rq worker`, fila `default`        |

Todos os comandos são executados **na raiz do repositório**.

## Gerar as imagens

As duas imagens saem do [`devops/Containerfile`](../Containerfile): o estágio `base` é comum a
elas, e `--target` escolhe qual gerar.

O build usa o `uv.lock`. Se ele não existir ou estiver desatualizado, rode `uv lock` antes.

```bash
docker build -f devops/Containerfile --target api -t exemplo-api .
docker build -f devops/Containerfile --target worker -t exemplo-worker .
```

## Executar

### 1. Senha do Redis

A imagem do cache lê a senha do arquivo `/run/secrets/cache_password`.

> [!IMPORTANT]
> Sem esse arquivo montado, o cache sobe **sem senha**.

```bash
# printf, para não gravar quebra de linha. O arquivo está no .gitignore.
printf '%s' 123123 > devops/docker/cache_password
```

### 2. Rede e containers

```bash
docker network create exemplo

docker run -d --name exemplo-cache --network exemplo \
  -e DFLY_proactor_threads=2 \
  -v "$PWD/devops/docker/cache_password:/run/secrets/cache_password:ro" \
  -v exemplo-cache:/data \
  luciano/general:cache-latest

docker run -d --name exemplo-worker --network exemplo \
  -e RQ_REDIS_URL=redis://default:123123@exemplo-cache:6379/0 \
  -v exemplo-data:/app/data \
  exemplo-worker

docker run -d --name exemplo-api --network exemplo -p 8000:8000 \
  -e RQ_REDIS_URL=redis://default:123123@exemplo-cache:6379/0 \
  -v exemplo-data:/app/data \
  exemplo-api
```

O `rq worker` lê o endereço e a senha da variável `RQ_REDIS_URL` (equivale a
`rq worker --url ...`). O `src/task.py` usa a mesma variável para enfileirar.

O `DFLY_proactor_threads=2` limita as threads do DragonflyDB. Ele exige 256 MB por thread e a
imagem limita a memória a 1 GB: sem o limite, em máquinas com mais de 4 CPUs o cache não sobe.

A porta 6379 não é publicada: o cache só é acessível pela rede `exemplo`, e não conflita com
um Redis que já esteja em uso na máquina.

## Testar

```bash
curl http://localhost:8000/info

# Enfileira uma tarefa a partir da API
docker exec exemplo-api python -c "
import time, task
from util.funcoes import soma
job = task.call(soma, 1, 2)
time.sleep(3)
print(job.return_value())"   # 3

docker logs exemplo-worker
```

## Parar e remover

```bash
docker rm -f exemplo-api exemplo-worker exemplo-cache
docker network rm exemplo

# Opcional: apaga o banco SQLite e os dados do cache
docker volume rm exemplo-data exemplo-cache
```
