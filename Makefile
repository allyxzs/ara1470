.PHONY: test demo grafico serve assets check clean
test:
	python3 -m unittest discover -s tests -v
demo:
	./bin/ara1470 demo
grafico:
	./bin/ara1470 grafico assets/grafico.svg
serve:
	./bin/ara1470 serve
assets:
	python3 tools/make_assets.py
check: test
	./bin/ara1470 grafico /tmp/ara1470-grafico-check.svg
	diff assets/grafico.svg /tmp/ara1470-grafico-check.svg
	./bin/ara1470 demo > /dev/null
	./bin/ara1470 schedule exemplo/pedidos.json > /dev/null
clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
