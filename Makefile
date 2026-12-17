.PHONY: build test demo grafico serve assets check clean
build:
	./bin/ara1138 --version
test:
	python3 -m unittest discover -s tests -v
demo:
	./bin/ara1138 demo
grafico:
	./bin/ara1138 grafico assets/grafico.svg
serve:
	./bin/ara1138 serve
assets:
	python3 tools/make_assets.py
check: test
	./bin/ara1138 grafico /tmp/ara1138-grafico-check.svg
	diff assets/grafico.svg /tmp/ara1138-grafico-check.svg
	./bin/ara1138 demo > /dev/null
	./bin/ara1138 plan exemplo/perfil.json > /dev/null
clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
