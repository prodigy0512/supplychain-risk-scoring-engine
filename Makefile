compose-up:
	cd infra && docker compose up -d --build

compose-down:
	cd infra && docker compose down -v

train:
	cd infra && docker compose run --rm trainer

logs:
	cd infra && docker compose logs -f --tail=200

test:
	pytest -q
