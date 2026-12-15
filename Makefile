.PHONY: test demo grafico serve assets check clean

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara682 demo

grafico:
	./bin/ara682 grafico assets/grafico.svg

serve:
	./bin/ara682 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara682 grafico /tmp/ara682-grafico-check.svg
	diff assets/grafico.svg /tmp/ara682-grafico-check.svg
	./bin/ara682 demo > /dev/null
	./bin/ara682 testar exemplo/suite-exemplo.json > /dev/null

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
