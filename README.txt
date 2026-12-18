7.3. kérdései

1. A Deployment egy pod több példányát biztosítja, felel a rollback-ért, verziófrissítésért és irányítja a ReplicaSeteket.
2. A ReplicaSet azért felel, hogy mindig a megfelelő számú pod fusson.
3. A Service a hálózati kommunikációt biztosítja podok között és a külvilág felé állandó végponttal, valamint a terheléselosztást kezeli.
4. A Deployment és ReplicaSet figyelik a kívánt és jelenlegi állapotot, így egy törölt pod után a ReplicaSet indít egy újat helyette, és a Service csak "Ready" állapotú podokra küld forgalmat, ezért a rendszer nem omlik össze.
5. Pod törlésnél a HPA replikaszáma nem csökken, mert a kívánt replikaszámért felel, de kevesebb pod esetén egy podra több feladat esik, így felfelé skálázhat.