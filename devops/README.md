# DevOps

Instruções para gerar as imagens da aplicação (API e worker) e executá-las com o cache.

- [Docker](docker/README.md)
- [Podman](podman/README.md)

As imagens são as mesmas nas duas ferramentas e estão definidas no [`Containerfile`](Containerfile):

```
base ─┬─ api     uvicorn init:app (porta 8000)
      └─ worker  rq worker
```
