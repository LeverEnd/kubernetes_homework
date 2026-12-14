1. Egy pod több példányát biztosítja, felel a rollback-ért, verziófrissítésért és irányítja a ReplicaSeteket.
2. Azért felel, hogy mindig a megfelelő számú pod fusson.
3. A hálózat biztosítása podok között és a külvilág felé állandó végponttal, valamint terheléseloszlást kezeli.
4. A Deployment és ReplicaSet figyelik a kívánt és jelenlegi állapotot, így egy törölt pod után a ReplicaSet indít egy újat helyette.
5. Törlésnél a HPA replica szám nem csökken, de kevesebb pod esetén egy podra több feladat esik, így felfele skálázhat.

