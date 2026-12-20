# Task Manager

Gerenciador de tarefas de linha de comando em Python (somente biblioteca padrão).

## Demonstração

![Demonstração ilustrativa do terminal: adicionar, listar e concluir uma tarefa fictícia.](docs/demo.svg)

A animação é ilustrativa e pode aparecer estática se a animação estiver desativada. Para testar de verdade, execute `python task_manager.py` em uma pasta descartável: escolha `1` e digite “Revisar relatório”, escolha `2` para listar e `3` com o número `1` para concluir. Escolha `5` e reabra para confirmar a persistência.

## Funcionalidades

- Adicionar tarefa (descrição vazia é rejeitada)
- Listar tarefas
- Marcar tarefa como concluída
- Excluir tarefa

As tarefas ficam em `tasks.json` no diretório atual (ignorado pelo git). Se o arquivo
estiver ilegível ou corrompido, o programa encerra com aviso e o preserva.
As gravações são atômicas; use uma instância da aplicação por vez.

## Requisitos

- Python 3.9+

## Execução

```bash
git clone https://github.com/Lelolima/Task-manager-app.git
cd Task-manager-app
python task_manager.py
```

## Testes e lint

```bash
pip install pytest ruff
ruff check .
pytest -q
```

## Variáveis de ambiente

Nenhuma.

## CI

`.github/workflows/ci.yml` roda lint (ruff), testes (pytest) e compilação a cada push/PR.

## Licença

MIT — ver `LICENSE`.
