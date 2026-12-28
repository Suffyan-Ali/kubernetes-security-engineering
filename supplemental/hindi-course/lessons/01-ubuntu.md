# Ubuntu पर isolated lab बनाना

**आज का परिणाम** आपके अपने laptop पर एक छोटा local cluster। Docker उसका node चलाता है। Minikube cluster तैयार करता है। kubectl Kubernetes API से बात करता है। Calico Pod के network rules लागू करता है।

## 1. Laptop की जाँच

```bash
cat /etc/os-release
uname -m
nproc
free -h
df -h "$HOME"
id
command -v docker || true
command -v minikube || true
```

इस lab का आधार Ubuntu 24.04 LTS, Bash, amd64 या arm64, local Docker Engine और IPv4 है। कम से कम 2 CPU, lab के लिए 4 GiB RAM और लगभग 20 GiB खाली जगह का बजट रखें। Laptop पर 8 GiB या ज़्यादा RAM सुविधाजनक है। पहली बार downloads के लिए internet चाहिए। 4 GiB वाले laptop पर पहले offline अभ्यास करें। Container host kernel साझा करता है। इसीलिए privileged container या Docker socket को सामान्य app permission न समझें।

## 2. Docker पहले से है तो यह जाँचें

```bash
docker version
docker context show
docker info
```

Client और Server दोनों दिखें और server local हो तो step 4 पर जाएँ। Docker Desktop, Podman, पुराने Docker packages या किसी काम के cluster वाले computer पर existing installation को हटाएँ नहीं। पहले [Docker Ubuntu guide](https://docs.docker.com/engine/install/ubuntu/) से compatibility जाँचें।

## 3. केवल साफ Ubuntu पर नया Docker Engine

पहले देखें कि किसी existing package को बदलना तो नहीं पड़ेगा। Existing setup मिलने पर नीचे की installation छोड़ दें।

```bash
dpkg -l | grep -E '^ii +(docker|containerd|podman|runc)' || true
ls /etc/apt/sources.list.d/ | grep docker || true
```

नई मशीन पर Docker की signed apt repository जोड़ें। एक command में error आए तो रुकें।

```bash
sudo apt update
sudo apt install -y ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
. /etc/os-release
sudo tee /etc/apt/sources.list.d/docker.sources >/dev/null <<EOF
Types: deb
URIs: https://download.docker.com/linux/ubuntu
Suites: ${UBUNTU_CODENAME:-$VERSION_CODENAME}
Components: stable
Architectures: $(dpkg --print-architecture)
Signed-By: /etc/apt/keyrings/docker.asc
EOF
sudo apt update
sudo apt install docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo systemctl enable --now docker
sudo docker run --rm hello-world
```

**महत्वपूर्ण** Docker group की membership host पर root जैसी शक्ति देती है। केवल अपने भरोसेमंद single-user lab account पर यह समझकर नीचे का विकल्प चुनें। Company laptop पर approved local setup या dedicated Ubuntu VM इस्तेमाल करें। Socket को सबके लिए writable न बनाएँ।

```bash
sudo usermod -aG docker "$USER"
```

पूरा logout और login करें। वापस project folder में आएँ। `docker info` अब बिना sudo के चलना चाहिए। [Docker group की सुरक्षा](https://docs.docker.com/engine/install/linux-postinstall/) पढ़ें।

## 4. Minikube और matching kubectl

```bash
cd "$HOME/Projects/kubernetes-security-engineering/supplemental/hindi-course"
export PATH="$HOME/.local/bin:$PATH"
cat bin/install-minikube
./bin/install-minikube
minikube version
./bin/lab doctor
```

Installer release metadata से version और SHA-256 लेकर binary मिलाता है। जाँच fail हो तो installation रुकती है। Checksum download की integrity जाँचता है। यह independent publisher verification की पूरी जगह नहीं लेता। पहले से installed binary को script बदलती नहीं है। GitHub access सीमित हो तो [Minikube की official installation](https://minikube.sigs.k8s.io/docs/start/) और [release checksums](https://github.com/kubernetes/minikube/releases) देखें।

## 5. अपना cluster बनाइए

```bash
cat bin/lab
./bin/lab start
./bin/lab status
./bin/lab k version
./bin/lab k get nodes
./bin/lab k get pods -A
```

Script `minikube start -p ksec-lab --driver=docker --cni=calico --cpus=2 --memory=4096` चलाती है। इसी नाम के पुराने profile को अपने आप नहीं अपनाती। Kubeconfig `~/.local/state/ubuntu-ksec-course/config` में रहता है। Credentials और profile की दूसरी files `~/.minikube` में हो सकती हैं। दोनों private रखें। Matching kubectl पहली बार Minikube डाउनलोड करता है। kubectl को अलग install करना आवश्यक नहीं।

**Checkpoint** node Ready, CoreDNS Running, Calico node DaemonSet की desired और ready संख्या बराबर। Actual versions notes में लिखें। Calico दिखना केवल पहला संकेत है। Week 05 में enforcement जाँचेंगे। काम रोकने के लिए `./bin/lab stop`, अगली बार `./bin/lab start`। मौजूदा lab की files बची रहेंगी।

**Interview** Docker चल रहा है, फिर भी Pod क्यों Pending हो सकता है? Scheduler को पर्याप्त CPU या memory न मिले, node Ready न हो, कोई taint हो या storage उपलब्ध न हो। Pod के Events पढ़कर कारण तय करें।
