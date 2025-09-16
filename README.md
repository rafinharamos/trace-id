# README — Demo de propagação de `X-HUBLE-TRACE-ID`

Este projeto demonstra rastreabilidade ponta-a-ponta usando um **header de trace** comum entre 3 apps:

- **BFF** em **FastAPI** (porta **9000**)
- **API A** em **Django + DRF** (porta **9001**)
- **API B** em **Chalice** (porta **9002**)

Todas usam a mesma **lib de trace**.  
O middleware **cria** um `X-HUBLE-TRACE-ID` (UUID v4) quando a requisição **não traz** o header, **propaga** nas chamadas downstream e **devolve** o mesmo header na **resposta**.

---

## Subir o ambiente

```bash
docker compose down -v
docker compose up --build
```

### Health rápido

```bash
curl -s http://localhost:9000/health
curl -s http://localhost:9002/health
```

---

## Endpoints

- **BFF (FastAPI)**
  - `GET /fanout` → chama Django `/alpha`, Django `/beta` e Chalice `/gamma`; retorna JSON agregado
  - `GET /debug/fanout_headers` → **DEBUG**: mostra o header recebido pelo BFF, o header **enviado** para cada upstream e o header **recebido** nas respostas

- **Django/DRF**
  - `GET /alpha`
  - `GET /beta`

- **Chalice**
  - `GET /gamma`
  - `GET /health`

---

## Caso 1 — **Sem header** (middleware **gera** o trace)

> Mostra que o BFF cria um UUID e o mesmo valor percorre todas as chamadas.

```bash
# Ver o que o BFF recebeu/enviou/recebeu dos upstreams
curl -s http://localhost:9000/debug/fanout_headers | jq

# Conferir que o BFF devolve o header na própria resposta
curl -i -s http://localhost:9000/fanout | grep -i X-HUBLE-TRACE-ID
```

> Sem `jq`? Remova o `| jq` (ele só formata o JSON).

---

## Caso 2 — **Com header fixo** (você **fornece** o trace)

Exemplo usando o UUID que você gerou:  
`4a750618-2ad1-494f-9142-bbe0a6e55874`

```bash
# Debug: confirmar entrada/saída no BFF e upstreams com o header fixo
curl -s -H "X-HUBLE-TRACE-ID: 4a750618-2ad1-494f-9142-bbe0a6e55874"   http://localhost:9000/debug/fanout_headers | jq

# Ver que o BFF devolve o mesmo header na resposta
curl -i -s -H "X-HUBLE-TRACE-ID: 4a750618-2ad1-494f-9142-bbe0a6e55874"   http://localhost:9000/fanout | grep -i X-HUBLE-TRACE-ID

# (Opcional) Checar diretamente nos serviços
curl -i -s -H "X-HUBLE-TRACE-ID: 4a750618-2ad1-494f-9142-bbe0a6e55874"   http://localhost:9001/alpha | grep -i X-HUBLE-TRACE-ID

curl -i -s -H "X-HUBLE-TRACE-ID: 4a750618-2ad1-494f-9142-bbe0a6e55874"   http://localhost:9002/gamma | grep -i X-HUBLE-TRACE-ID
```

### Como gerar um UUID v4 fixo (se quiser outro)

- **Linux/macOS**
  ```bash
  uuidgen
  # ou
  python3 -c 'import uuid; print(uuid.uuid4())'
  ```

- **Windows (PowerShell)**
  ```powershell
  [guid]::NewGuid().Guid
  ```

---

## O que esperar

- **Sem header**: em `/debug/fanout_headers`, `bff_inbound_header` será `null` e um **mesmo UUID** (gerado pela lib) aparecerá em `sent_to_upstream` e `received_from_upstream`.
- **Com header fixo**: o valor enviado em `X-HUBLE-TRACE-ID` aparecerá **igual** em:
  - `bff_inbound_header`
  - headers **enviados** pelo BFF para Django/Chalice
  - headers **recebidos** de volta nas **respostas** de cada serviço
  - **e** no header da **resposta** do próprio BFF (`/fanout`)

---

## Dicas & Troubleshooting

- Se `/_debug/fanout_headers` responder 404, use **`/debug/fanout_headers`** (sem underscore), que é o path ativo.
- Se o BFF retornar **500** no `/fanout`, veja os logs:
  ```bash
  docker compose logs -f fastapi_bff
  docker compose logs -f djangoapi
  docker compose logs -f chaliceapi
  ```
- Depois de alterar código, faça rebuild:
  ```bash
  docker compose up --build
  ```
- `jq` é **opcional** (apenas formata JSON).
