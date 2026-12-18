run: 
	python src/main.py

production:
	python src/main.py

freeze:
	pip freeze > requirements.txt

#? git
save:
	git add . && git commit

ready:
	git add . && git commit && git push

up:
	railway up

up-sport-home:
	railway up --project=3bec8e0a-cf93-45be-b47d-473981fdb66c --environment=d884b956-7c8b-4fe7-86b8-58efc1a70caa --service=1ca03059-326b-450c-af75-0139c046f7ca

up-freelance:
	railway up --project 1da0b60b-461f-41dd-ad5d-40d86fff711b \
	--environment production \
	--service freelance-bot

# OCI. Replace VM_HOST, VM_KEY, and VM_CIDR before ssh or vm-firewall.
VM_HOST ?= 127.0.0.1
VM_USER ?= ubuntu
VM_KEY ?= $(HOME)/.ssh/sport-home-oracle.key
VM_CIDR ?= 203.0.113.0/24
VM_APP ?= /srv/sport-home-bot
VM_ARCH ?= linux/amd64
IMAGE_NAME ?= ghcr.io/expand-platform/bots-factory
VM_SSH = ssh -i $(VM_KEY) $(VM_USER)@$(VM_HOST)
VM_SCP = scp -i $(VM_KEY)
VM_CONNECTION = $(VM_USER)@$(VM_HOST):$(VM_APP)

docker-up:
	docker compose --env-file .env.docker up -d --build

docker-down:
	docker compose --env-file .env.docker down

image:
	docker buildx build --platform $(VM_ARCH) -t $(IMAGE_NAME):$$(git rev-parse --short HEAD) -t $(IMAGE_NAME):latest --push .

ssh:
	$(VM_SSH)

vm-bootstrap:
	$(VM_SSH) "sudo sh -c 'echo iptables-persistent iptables-persistent/autosave_v4 boolean true | debconf-set-selections && echo iptables-persistent iptables-persistent/autosave_v6 boolean true | debconf-set-selections'"
	$(VM_SSH) "sudo DEBIAN_FRONTEND=noninteractive apt-get update && sudo DEBIAN_FRONTEND=noninteractive apt-get install -y ca-certificates curl docker-compose-v2 docker.io iptables-persistent"
	$(VM_SSH) "sudo mkdir -p $(VM_APP)/deploy/oci && sudo chown -R $(VM_USER):$(VM_USER) $(VM_APP)"
	$(VM_SSH) "sudo systemctl enable --now docker && sudo usermod -aG docker $(VM_USER)"

vm-sync:
	$(VM_SSH) "sudo mkdir -p $(VM_APP)/deploy/oci && sudo chown -R $(VM_USER):$(VM_USER) $(VM_APP)"
	$(VM_SCP) docker-compose.prod.yml $(VM_CONNECTION)/docker-compose.prod.yml
	$(VM_SCP) .env.prod $(VM_CONNECTION)/.env
	$(VM_SSH) "chmod 600 $(VM_APP)/.env && sed -i 's/\r$$//' $(VM_APP)/.env $(VM_APP)/docker-compose.prod.yml"
	$(VM_SCP) -r deploy/oci $(VM_CONNECTION)/deploy/

vm-firewall:
	$(VM_SSH) "sudo mkdir -p /etc/sport-home-bot /etc/iptables && echo $(VM_CIDR) | sudo tee /etc/sport-home-bot/admin-cidr >/dev/null && sudo chmod 600 /etc/sport-home-bot/admin-cidr && sudo sed 's|__ADMIN_CIDR__|$(VM_CIDR)|g' $(VM_APP)/deploy/oci/iptables.rules | sudo tee /etc/iptables/rules.v4 >/dev/null"
	$(VM_SSH) "printf '%s\n' '*filter' ':INPUT DROP [0:0]' ':FORWARD ACCEPT [0:0]' ':OUTPUT ACCEPT [0:0]' '-A INPUT -i lo -j ACCEPT' '-A INPUT -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT' '-A INPUT -p ipv6-icmp -j ACCEPT' 'COMMIT' | sudo tee /etc/iptables/rules.v6 >/dev/null"
	$(VM_SSH) "sudo iptables -F INPUT && sudo iptables -P INPUT ACCEPT && sudo iptables -A INPUT -i lo -j ACCEPT && sudo iptables -A INPUT -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT && sudo iptables -A INPUT -p icmp -j ACCEPT && sudo iptables -A INPUT -p tcp -s $(VM_CIDR) --dport 22 -j ACCEPT && sudo iptables -P FORWARD ACCEPT && sudo iptables -P OUTPUT ACCEPT && sudo iptables -P INPUT DROP"
	$(VM_SSH) "sudo ip6tables -F INPUT && sudo ip6tables -P INPUT ACCEPT && sudo ip6tables -A INPUT -i lo -j ACCEPT && sudo ip6tables -A INPUT -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT && sudo ip6tables -A INPUT -p ipv6-icmp -j ACCEPT && sudo ip6tables -P FORWARD ACCEPT && sudo ip6tables -P OUTPUT ACCEPT && sudo ip6tables -P INPUT DROP"

vm-deploy:
	$(VM_SSH) "cd $(VM_APP) && docker compose -f docker-compose.prod.yml pull bot && docker compose -f docker-compose.prod.yml up -d && docker image prune -f"

db-export:
	@test -n "$(MONGO_URL)" || (echo "Usage: MONGO_URL=... DATABASE_NAME=... make db-export" && exit 1)
	@test -n "$(DATABASE_NAME)" || (echo "Usage: MONGO_URL=... DATABASE_NAME=... make db-export" && exit 1)
	mkdir -p backup/db/railway
	docker run --rm -e MONGO_URL -e DATABASE_NAME -v "$(CURDIR)/backup/db/railway:/dump" mongo:7 sh -c 'mongodump --uri="$$MONGO_URL" --db="$$DATABASE_NAME" --gzip --archive=/dump/sport-home-'"$$(date +%Y-%m-%d_%H-%M-%S)"'.archive.gz'

db-import:
	@test -n "$(dump)" || (echo "Usage: make db-import dump=backup/db/railway/<file>.archive.gz" && exit 1)
	$(VM_SCP) $(dump) $(VM_USER)@$(VM_HOST):/tmp/sport-home.restore.archive.gz
	$(VM_SSH) 'cd $(VM_APP) && docker compose -f docker-compose.prod.yml up -d mongo && docker compose -f docker-compose.prod.yml exec -T mongo sh -c '\''mongorestore --gzip --archive --drop -u "$$MONGO_INITDB_ROOT_USERNAME" -p "$$MONGO_INITDB_ROOT_PASSWORD" --authenticationDatabase admin'\'' < /tmp/sport-home.restore.archive.gz && rm -f /tmp/sport-home.restore.archive.gz'
