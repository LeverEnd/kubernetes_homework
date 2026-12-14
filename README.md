3\. A "docker build -t leverend/gmezgs-image:1.0 ./python-app/" paranccsal buildelem az image-et Docker Desktopon a "gmezgs.image:1.0" névvel ami a yaml fájlokban is meg van adva. A /python-app mappában van a Dockerfile.

4\. A "kubectl apply -f k8s/ -n gmezgs" parancsot használtam, a 8 yaml fájl a k8s mappában van, így egyszerre lehet őket deployolni. Ez mind a gmezgs névtérben történik.

