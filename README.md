## 1. Application overview
A projekt egy konténer alapú Kubernetes webalkalmazás nginx frontenddel, python backenddel, horizontális skálázással, terhelésgenerátorral, mindez Helm charttal is megoldva.
- Nginx frontend: Egy html felületet szolgál ki ConfigMapből, és továbbítja az api kéréseket a backend felé. Kívülről NodePort Service-en keresztül érhető el.
- Python backend: Egyedi Docker image-ből futó API szerver, amit belső ClusterIP Service tesz elérhetővé.
- Terhelésgenerátor: Ugyanazt a python image-et használja kliensként, és ConfigMapből kapott paraméterek alapján HTTP-terhelést küld a backendre.
- Automatikus skálázás: HorizontalPodAutoscaler, ami a CPU-kihasználtság alapján 2 és 5 replika között automatikusan skálázza a Python backend podokat.
- Helm chart és telepítő szkript: Egy yaml fájlokat összefogó csomag, amivel könnyen paraméterezhetők az értékek, könnyen telepíthető, frissíthető és eltávolítható.

## 2. Architecture
![Architecture](images/Kubernetes_architecture-1.png)

## 3. Docker image creation
A `docker build -t leverend/gmezgs-image:1.0 ./python-app/` paranccsal buildelem az image-et Docker Desktopon a "leverend/gmezgs-image:1.0" névvel, ami a yaml fájlokban is meg van adva. A python-app mappában van a Dockerfile. A `docker push leverend/gmezgs-image:1.0` ("2.0" későbbi feladatban) paranccsal feltöltöm Docker Hubra.

## 4. Kubernetes deployment
Miután létrehoztam a névteret (`kubectl create namespace gmezgs`), a `kubectl apply -f k8s/ -n gmezgs` paranccsal deployoltam, a 8 yaml fájl a k8s mappában van, így egyszerre lehet őket deployolni. Ez mind a gmezgs névtérben történik. Létrejön a 3 Deployment (nginx, python, load generator), a 2 Service (nginx, python), a 2 ConfigMap (nginx, load generator) és a HPA. 

## 5. Load generation
A load generatorhoz tartozik egy Deployment és egy ConfigMap. A ConfigMap-ben állítom be a terhelés nagyságát, itt megadom a backend URL-t (BACKEND_URL), a kérések közötti időt (REQUEST_INTERVAL), a számítás hosszát (COMPUTE_DURATION), és a maximum egyidejűleg futtatható kérések számát (CONCURRENT_REQUESTS). A Deploymentben átállítom az appot terhelésgenerátor módba (APP_MODE=load-generator), átveszem a ConfigMap-ben beállított értékeket, valamint megadom a minimális és maximális memória és CPU igényeket. Értékek beállítása után a `kubectl rollout restart deployment/python-load-generator -n gmezgs` paranccsal a podban is frissülnek az értékek.

## 6. Resource management 
Az 5. fejezet kérdései ezt lefedik:
1. A Deploymentben a request a konténer minimális, a limit a maximális CPU- és memóriakapacitása. A request alapján ütemezi a Kubernetes a podot.
2. CPU limit túllépés esetén a konténer nem áll le, viszont lassabb lesz a feldolgozási sebesség a CPU throttling (CPU idő korlátozás) miatt.
3. A memória nem tud túllépni egy konténer limitjén, így a feladat lelövődik (OOMKilled), a konténer újraindul.
4. A HPA a requests.cpu alapján számolja a százalékos terhelést, így anélkül nem tud skálázni.
5. A python-backend podok fogyasztják a legtöbb CPU-t, mert egy CPU intenzív while ciklust futtatnak. A load-generator csak hálózati válaszra vár, az nginx pedig nem kap forgalmat a belső tesztben.

## 7. HPA
A HPA yaml fájlban meg van adva a skálázni kívánt Deployment (python-backend), a skálázásra szánt minimum (2) és maximum (5) podok száma, valamint hogy mi alapján történjen a skálázás. Ebben az esetben a CPU-kihasználtságot figyeljük. A requests.cpu érték a viszonyítási alap. A százalékos kihasználtság (utilization) a CPU-fogyasztás és requests.cpu hányadosából számolható ki. Ezt a százalékos értéket hasonlítja össze a HPA-nál beállított 50%-os értékkel, amit ha túllép, vagy alá esik, annak megfelelően skálázza a podok számát. Az ehhez tartozó demonstráció a 10. pontnál látható.

## 8. Fault tolerance
Akár olyan podot törlünk, amiből több példányunk is van (python), akár olyat, amiből csak egy (nginx), a ReplicaSet gondoskodik arról, hogy mindig indítson helyette egy új podot. Míg a backenden mindig több podunk van, így törlésnél nem fog leállni a rendszer, a frontendnél mindig csak egy van, így ott egy kis időre megszakad, amíg az új pod "Running" állapotú nem lesz. (A 7.3. kérdéseire a válasz megtalálható a külön README.txt fájlban)

## 9. Helm
A Helm működéséhez kellenek a template-ek, amik az eredeti yaml fájljaink, csak a változtatni kívánt értékeket változókként írjuk bele, a hozzájuk tartozó értékek pedig egy values.yaml fájlban vannak. Emellett kell egy Chart.yaml fájl, amiben az API verziója, a chart neve és verziója van. Telepíteni a deploy.sh fájllal lehet a `./deploy.sh` paranccsal, ha upgrade-elni szeretnénk, akkor a values.yaml-ben a változók átírása után, a szkriptet újból lefuttatva megtörténik a frissítés, ez a "REVISION" értékénél is látszik, hogy nőtt. A környezetet törölni a `helm uninstall webapp -n gmezgs` paranccsal kell. Minden Helmhez tartozó yaml fájl által létrehozott erőforrás és a Helm előzményei is (a REVISION értéke ismét 1-ről indul) törlődik, viszont a névtér nem, mert az a charton kívül jött létre.

## 10. Test results

Node IP megkeresése és a frontend elérése curl-lel:

![Accessing the frontend](images/image.png)

Sikeres kommunikáció a backenddel. Látható a visszakapott beállított üzenet (/api/message), a backend info háromszor különböző pod nevekkel (/api/info), és a számítás eredménye (/api/compute):

![Calling /api/*](images/image-1.png)

Alacsony szinten használt load generator esetén a CPU-kihasználtság és a podok. REQUEST_INTERVAL=15, COMPUTE_DURATION=1, CONCURRENT_REQUESTS=1 értékek esetén 2 backend pod fut:

![Backend replicas and resource consumption before workload increase](images/image-2.png)

Közepes szinten használt load generator esetén a CPU-kihasználtság és a podok. REQUEST_INTERVAL=10, COMPUTE_DURATION=1, CONCURRENT_REQUESTS=1 értékek esetén marad a 2 backend pod:

![Backend replicas and resource consumption after a little workload increase](images/image-3.png)

Magas szinten használt load generator esetén a CPU-kihasználtság és a podok. REQUEST_INTERVAL=1, COMPUTE_DURATION=10, CONCURRENT_REQUESTS=10 értékek esetén az 50%-os célérték át lett lépve, felskálázódott 5 backend podra:

![Backend replicas and resource consumption after a big workload increase](images/image-4.png)

A podok CPU- és memóriakihasználtsága külön-külön, magas szinten használt load generator esetén. A backend podok dolgoznak a legjobban a 6. pontban említett while ciklus miatt:

![Resource consumption for separate pods](images/image-5.png)

Load generator alacsony szintre visszaállítása után a célérték visszaesett 50% alá, így a HPA visszaskálázta a backend podokat 2-re:

![Backend replicas and resource consumption after workload decrease](images/image-6.png)

Itt látható, hogy sikeres volt a skálázás:

![Successful scaling](images/image-8.png)

Backend pod törlése esetén a ReplicaSet újabb podot indít a törölt helyére. A törölt "-9s7hx" végződésű pod helyére létrejött a "-pnww5" végződésű:

![Automatically restored backend pod](images/image-9.png)

Ezek után is elérjük a backendet:

![Automatically restored backend pod test](images/image-10.png)

A ReplicaSet frontend pod törlése után is indít egy újat. A curl parancs mutatja, hogy az új pod is működik:

![Automatically restored frontend pod and test](images/image-11.png)

Az nginx frontend ConfigMap fájlját, ami tartalmazza a .html és .conf fájlok tartalmát, átírtam, hogy a weboldalon megjelenjen a "V2". A fájl rollout-ja után a podban is megjelenik a változtatás, a curl-lel látjuk, hogy működött:

![Updating nginx configuration](images/image-12.png)

Átírtam az /api/message üzenetét, majd build-eltem az image-et új verzióval:

![Building new image](images/image-13.png)

Majd pusholtam:

![Deploying new image](images/image-14.png)

Először 2 új pod elindul, majd a régi verziójú image 2 backend podja leáll:

![Rolling update](images/image-15.png)

Az /api/message-et curl-ölve megkapjuk az új üzenetet:

![Working new image](images/image-16.png)

A load generator ConfigMap-jében is átírtam néhány paramétert és apply-oltam. Az új értékekkel a CPU-kihasználtság megugrott és a podok száma megnőtt 5-re ugyanúgy, ahogy a load generator tesztelésénél is látszik. Az adatok frissítése sikeres volt anélkül, hogy újra létre kellett volna hozni az összes Kubernetes erőforrást:

![Changed values](images/image-17.png)

Miután töröltem az előző erőforrásokat, validáltam a Helm chartot és rendereltem az új Kubernetes erőforrásokat, futtattam a szkriptet, amivel létrejött a Helm alapú környezet (másodjára sikerült, ezért a REVISION értéke már 2):

![Helm deploying](images/image-19.png)

Itt láthatóak a létrejött Helm környezet információi:

![Inspecting the release](images/image-20.png)

Az nginx frontend Deployment CPU és memória erőforrás limit és request értékeit fogom átírni, itt vannak az eredeti értékek:

![Helm before upgrading](images/image-21.png)

A szkript újbóli futtatása után frissültek az értékek:

![Helm after upgrading](images/image-22.png)

A Helm környezet törlésével törlődött minden Kubernetes erőforrás is:

![Uninstalling Helm application](images/image-23.png)

A szkript újbóli futtatásával egyszerűen létrehozható megint a környezet:

![Redeploying Helm](images/image-24.png)