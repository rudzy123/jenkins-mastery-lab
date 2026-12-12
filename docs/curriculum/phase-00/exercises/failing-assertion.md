# Deliberate test failure

Do this in a temporary file. Do not commit it. Delete it when you can explain the output.

Create `tests/test_scratch.py` with:

```python
def test_predict_this(client):
    response = client.post("/tasks", json={"title": "scratch"})
    assert response.status_code == 200
```

Before you run it, write down:

- the status code you think `POST /tasks` actually returns
- whether pytest will say `passed` or `failed`
- which failure class this is, using `docs/troubleshooting/failure-classes.md`

Then:

```bash
. .venv/bin/activate
pytest tests/test_scratch.py
```

Read the assertion diff. Delete `tests/test_scratch.py`. Run `make test` and confirm the real suite is green again.

The expected status and the failure class are in `docs/curriculum/SOLUTIONS.md` under Phase 00. Open that after you have written your prediction.
