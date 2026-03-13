import sys
import copy
import random
from collections import deque

# ==========================================
# KONSTANTE
# ==========================================
ZELENI = '\U0001F7E2'  # 🟢
CRVENI = '\U0001F534'  # 🔴
PRAZNO = '\u26AA'  # ⚪

# Parametri za AI
MAX_DUBINA = 3          # Koliko poteza unapred gleda (3 je ok za Python, 4 može biti sporo)
BESKONACNO = float('inf')

class AtollTabla:
    def __init__(self, n):
        self.n = n
        self.velicina_matrice = 2 * n - 1
        self.max_sirina = 2 * n - 1
        self.stanje = {}

        # Strukture za čuvanje ostrva oko table (Vizuelno)
        self.ukrasi_gore = [None] * n
        self.ukrasi_dole = [None] * n
        self.ukrasi_levo = {}
        self.ukrasi_desno = {}

        # Struktura za LOGIKU (Mapiranje koordinata u ID ostrva 0-11)
        self.mapa_ostrva = {} 
        self.boje_ostrva = {}
        
        # Parametri pobede (m=12, d=7)
        self.d = 7 

        self.inicijalizuj_tablu()
        self.generisi_ostrva()

    def dohvati_broj_polja_i_offset(self, r):
        offset = abs((self.n - 1) - r)
        broj_polja = self.max_sirina - offset
        return broj_polja, offset

    def inicijalizuj_tablu(self):
        for r in range(self.velicina_matrice):
            cols, _ = self.dohvati_broj_polja_i_offset(r)
            for c in range(cols):
                self.stanje[(r, c)] = PRAZNO

    def generisi_ostrva(self):
        k = (self.n - 1) // 2
        if k < 1: return

        # 1) GORE (Strana 0)
        self.boje_ostrva[0] = CRVENI; self.boje_ostrva[1] = ZELENI
        for i in range(k):
            self.ukrasi_gore[i] = CRVENI
            self.mapa_ostrva[(0, i)] = 0

        cols_top, _ = self.dohvati_broj_polja_i_offset(0)
        for i in range(k):
            idx = -(i + 2)
            if abs(idx) <= self.n:
                self.ukrasi_gore[idx] = ZELENI
                c_idx = cols_top - (i + 1)
                self.mapa_ostrva[(0, c_idx)] = 1

        # 4) DOLE (Strana 3)
        self.boje_ostrva[6] = CRVENI; self.boje_ostrva[7] = ZELENI
        cols_bot, _ = self.dohvati_broj_polja_i_offset(self.velicina_matrice - 1)
        for i in range(k):
            self.ukrasi_dole[-(i + 1)] = CRVENI 
            c_idx = cols_bot - (i + 1)
            self.mapa_ostrva[(self.velicina_matrice - 1, c_idx)] = 6
        for i in range(k):
            idx = i + 1
            if idx < self.n:
                self.ukrasi_dole[idx] = ZELENI 
                self.mapa_ostrva[(self.velicina_matrice - 1, i)] = 7

        # 2. i 6. BOČNA OSTRVA (Gornja polovina)
        self.boje_ostrva[2] = CRVENI; self.boje_ostrva[11] = ZELENI 
        self.boje_ostrva[3] = ZELENI; self.boje_ostrva[10] = CRVENI 
        for r in range(k):
            self.ukrasi_desno[r] = CRVENI
            cols, _ = self.dohvati_broj_polja_i_offset(r)
            self.mapa_ostrva[(r, cols-1)] = 2
            self.ukrasi_levo[r] = ZELENI
            self.mapa_ostrva[(r, 0)] = 11
        for r in range(k):
            row_idx = (self.n - 2) - r
            self.ukrasi_desno[row_idx] = ZELENI
            cols, _ = self.dohvati_broj_polja_i_offset(row_idx)
            self.mapa_ostrva[(row_idx, cols-1)] = 3
            self.ukrasi_levo[row_idx] = CRVENI
            self.mapa_ostrva[(row_idx, 0)] = 10

        # 3. i 5. BOČNA OSTRVA (Donja polovina)
        self.boje_ostrva[4] = CRVENI; self.boje_ostrva[9] = ZELENI
        self.boje_ostrva[5] = ZELENI; self.boje_ostrva[8] = CRVENI
        start_row = self.n
        for r in range(k):
            row_idx = start_row + r
            self.ukrasi_desno[row_idx] = CRVENI
            cols, _ = self.dohvati_broj_polja_i_offset(row_idx)
            self.mapa_ostrva[(row_idx, cols-1)] = 4
            self.ukrasi_levo[row_idx] = ZELENI
            self.mapa_ostrva[(row_idx, 0)] = 9
        for r in range(k):
            row_idx = self.velicina_matrice - 1 - r
            self.ukrasi_desno[row_idx] = ZELENI
            cols, _ = self.dohvati_broj_polja_i_offset(row_idx)
            self.mapa_ostrva[(row_idx, cols-1)] = 5
            self.ukrasi_levo[row_idx] = CRVENI
            self.mapa_ostrva[(row_idx, 0)] = 8

    def dohvati_susede(self, r, c):
        susedi = []
        susedi.append((r, c - 1)); susedi.append((r, c + 1))
        if r > 0:
            if r <= self.n - 1:
                susedi.append((r - 1, c - 1)); susedi.append((r - 1, c))
            else:
                susedi.append((r - 1, c)); susedi.append((r - 1, c + 1))
        if r < self.velicina_matrice - 1:
            if r < self.n - 1:
                susedi.append((r + 1, c)); susedi.append((r + 1, c + 1))
            else:
                susedi.append((r + 1, c - 1)); susedi.append((r + 1, c))
        return [p for p in susedi if p in self.stanje]

    def proveri_kraj(self, igrac):
        kamencici = [k for k, v in self.stanje.items() if v == igrac]
        if not kamencici: return False, 0

        visited = set()
        for start_node in kamencici:
            if start_node in visited: continue
            klaster = []
            q = deque([start_node])
            visited.add(start_node)
            while q:
                curr = q.popleft()
                klaster.append(curr)
                for sused in self.dohvati_susede(curr[0], curr[1]):
                    if self.stanje.get(sused) == igrac and sused not in visited:
                        visited.add(sused)
                        q.append(sused)
            
            ids_ostrva = set()
            for (r, c) in klaster:
                if (r, c) in self.mapa_ostrva:
                    id_ostrva = self.mapa_ostrva[(r, c)]
                    if self.boje_ostrva.get(id_ostrva) == igrac:
                        ids_ostrva.add(id_ostrva)
            
            lista_id = list(ids_ostrva)
            if len(lista_id) < 2: continue
            
            for i in range(len(lista_id)):
                for j in range(i+1, len(lista_id)):
                    id1 = lista_id[i]; id2 = lista_id[j]
                    diff = abs(id1 - id2)
                    put1 = diff + 1
                    put2 = (12 - diff) + 1
                    najkraci = min(put1, put2)
                    if najkraci >= self.d:
                        return True, najkraci
        return False, 0

    def da_li_je_potez_moguc(self, r, c):
        if (r, c) not in self.stanje: return False, "Polje ne postoji."
        if self.stanje[(r, c)] != PRAZNO: return False, "Polje je zauzeto."
        return True, "OK"

    def postavi_figuru(self, r, c, igrac):
        self.stanje[(r, c)] = igrac

    def ispisi_tablu(self):
        print("\n" + "ATOL TABLA".center(50))
        padding = "    "
        offset_vrh = abs((self.n - 1) - 0)
        uvlacenje_vrh = " " * (offset_vrh * 2 + 8)
        brojevi = [str(i).center(4) for i in range(1, self.n + 1)]
        print(padding + uvlacenje_vrh + "".join(brojevi))
        uvlacenje_ostrva_gore = " " * (offset_vrh * 2 + 4)
        str_ostrva_gore = [x if x else "  " for x in self.ukrasi_gore]
        print(padding + "  " + uvlacenje_ostrva_gore + "  ".join(str_ostrva_gore))
        for r in range(self.velicina_matrice):
            oznaka_reda = chr(65 + r).rjust(2)
            broj_polja, offset = self.dohvati_broj_polja_i_offset(r)
            uvlacenje = " " * (offset * 2)
            red_str = ""
            levo = self.ukrasi_levo.get(r, "  ")
            red_str += levo + "  "
            polja = [self.stanje.get((r, c), PRAZNO) for c in range(broj_polja)]
            red_str += "  ".join(polja)
            desno = self.ukrasi_desno.get(r, "  ")
            red_str += "  " + desno
            print(f"{oznaka_reda}  {uvlacenje}{red_str}")
        offset_dno = abs((self.n - 1) - (self.velicina_matrice - 1))
        uvlacenje_ostrva_dole = " " * (offset_dno * 2)
        str_ostrva_dole = [x if x else "  " for x in self.ukrasi_dole]
        print(padding + "  " + uvlacenje_ostrva_dole + "  ".join(str_ostrva_dole))
        uvlacenje_dno = " " * (offset_dno * 2)
        brojevi_dole = [str(i).center(4) for i in range(self.n, self.max_sirina + 1)]
        print(padding + uvlacenje_dno + "".join(brojevi_dole))
        print("\n")

    def brzo_kopiraj(self):
        """Kreira novu instancu table mnogo brže od deepcopy."""
        kopija = AtollTabla.__new__(AtollTabla)
        kopija.n = self.n
        kopija.velicina_matrice = self.velicina_matrice
        kopija.max_sirina = self.max_sirina
        kopija.d = self.d
        kopija.ukrasi_gore = self.ukrasi_gore
        kopija.ukrasi_dole = self.ukrasi_dole
        kopija.ukrasi_levo = self.ukrasi_levo
        kopija.ukrasi_desno = self.ukrasi_desno
        kopija.mapa_ostrva = self.mapa_ostrva
        kopija.boje_ostrva = self.boje_ostrva
        kopija.stanje = self.stanje.copy()
        return kopija


# ==========================================================
# OPERATORI PROMENE STANJA
# ==========================================================

def formiraj_sve_moguce_poteze(tabla):
    """
    Vraća listu slobodnih polja.
    OPTIMIZACIJA: Prvo vraća ona polja koja su SUSEDNA nekom već postavljenom kamenčiću.
    To tera AI da igra tamo gde je akcija (da blokira ili gradi), umesto nasumično po tabli.
    """
    potezi = []
    susedni_potezi = set()
    svi_prazni = []
    
    # 1. Nađi sva prazna polja koja su susedna nekom zauzetom polju
    for koord, val in tabla.stanje.items():
        if val != PRAZNO: # Ako je zauzeto
            # Pogledaj sve njegove susede
            for s in tabla.dohvati_susede(koord[0], koord[1]):
                if tabla.stanje.get(s) == PRAZNO:
                    susedni_potezi.add(s)
    
    # 2. Popuni listu: Prvo bitni (susedni), pa onda svi ostali (ako ih ima)
    # Ovo drastično ubrzava Alpha-Beta jer pre nailazi na dobre poteze
    bitni = list(susedni_potezi)
    
    # Ako je tabla prazna (početak igre), igraj u centar
    if not bitni:
        centar_r = tabla.n - 1
        return [(centar_r, centar_r)]
        
    # Ostatak praznih polja (koja nisu susedna ničemu - 'ostrva u moru')
    # Njih stavljamo na kraj liste, jer su verovatno loši potezi
    for koord, val in tabla.stanje.items():
        if val == PRAZNO:
            if koord not in susedni_potezi:
                potezi.append(koord)
                
    # Vraćamo spojenu listu: prvo bitni, pa nebitni
    return bitni + potezi

def formiraj_novo_stanje(tabla, potez, igrac):
    """Operator promene stanja: Vraća NOVI objekat table."""
    nova_tabla = tabla.brzo_kopiraj()
    if potez in nova_tabla.stanje:
        nova_tabla.postavi_figuru(potez[0], potez[1], igrac)
    return nova_tabla

def formiraj_sva_moguca_stanja(tabla, igrac):
    stanja = []
    potezi = formiraj_sve_moguce_poteze(tabla)
    for p in potezi:
        stanja.append(formiraj_novo_stanje(tabla, p, igrac))
    return stanja


# ==========================================================
# FAZA III: HEURISTIKA I MINIMAX ALGORITAM
# ==========================================================

# =================================================================
# NOVA AGRESIVNA HEURISTIKA - FAZA III (FINALNA VERZIJA)
# =================================================================

def izracunaj_cenu_puta(tabla, igrac, start_ostrvo, cilj_ostrvo):
    """
    Računa MINIMALAN broj kamenčića koje 'igrac' mora da doda
    da bi povezao start_ostrvo i cilj_ostrvo.
    0 = već su povezani
    1 = fali 1 kamenčić
    ...
    999 = nemoguće povezati (blokiran put)
    """
    # 1. Nađi sva polja koja pripadaju startnom ostrvu
    start_nodes = []
    cilj_nodes_set = set()
    
    for k, v in tabla.mapa_ostrva.items():
        if v == start_ostrvo:
            # Možeš krenuti odavde samo ako nije blokirano protivnikom
            if tabla.stanje.get(k) == igrac or tabla.stanje.get(k) == PRAZNO:
                cost = 0 if tabla.stanje.get(k) == igrac else 1
                start_nodes.append((k, cost))
        elif v == cilj_ostrvo:
            cilj_nodes_set.add(k)
            
    if not start_nodes or not cilj_nodes_set: return 999

    # 2. Dijkstra / BFS (traženje najjeftinijeg puta)
    # Priority Queue bi bio idealan, ali deque radi posao jer su težine samo 0 i 1
    # Queue čuva: (pozicija, trenutna_cena)
    q = deque(start_nodes)
    visited = {} # čuva najnižu cenu za svako polje
    
    for node, cost in start_nodes:
        visited[node] = cost
        
    min_final_cost = 999
    
    while q:
        curr, cost = q.popleft()
        
        # Ako je cena već veća od nađene najbolje, ne nastavljaj
        if cost >= min_final_cost: continue
        
        # Provera da li smo stigli
        if curr in cilj_nodes_set:
            # Ako je ciljno polje prazno, to košta 1 (uračunato), ako je moje, košta 0
            # Ali u start_nodes smo već uračunali cenu samog polja.
            # Moramo proveriti cenu samog ciljnog polja ako dolazimo sa strane
            final_c = cost
            if final_c < min_final_cost:
                min_final_cost = final_c
            continue
            
        # Susedi
        for s in tabla.dohvati_susede(curr[0], curr[1]):
            val = tabla.stanje.get(s)
            
            new_cost = cost
            if val == PRAZNO:
                new_cost += 1
            elif val == igrac:
                new_cost += 0 # Besplatno
            else:
                continue # Blokirano (protivnik), ne možemo tuda
                
            if new_cost < visited.get(s, 999):
                visited[s] = new_cost
                # Optimizacija za 0-1 BFS: Ako je težina 0, stavi na početak reda
                if new_cost == cost:
                    q.appendleft((s, new_cost))
                else:
                    q.append((s, new_cost))
                    
    return min_final_cost

def proceni_stanje(tabla, igrac):
    """
    Jednostavna i moćna heuristika:
    Score = (Koliko poteza fali Njemu) - (Koliko poteza fali Meni)
    """
    protivnik = CRVENI if igrac == ZELENI else ZELENI

    # 1. Provera kraja igre (najvažnije)
    win_ja, _ = tabla.proveri_kraj(igrac)
    if win_ja: return 100000
    win_on, _ = tabla.proveri_kraj(protivnik)
    if win_on: return -100000

    # 2. Pronađi najbolji (najkraći) put za mene i za njega
    def nadji_min_do_pobede(koji_igrac):
        min_poteza = 999
        
        # Proveri sve parove ostrva koji donose pobedu (d >= 7)
        # Ima ih 12 ostrva.
        # Da ne bi bilo presporo, grupišemo ostrva po bojama.
        # Moja ostrva su npr. 1, 3, 5, 7, 9, 11 (Zeleni)
        
        moja_ostrva_ids = [i for i in range(12) if tabla.boje_ostrva.get(i) == koji_igrac]
        
        for i in range(len(moja_ostrva_ids)):
            for j in range(i+1, len(moja_ostrva_ids)):
                id1 = moja_ostrva_ids[i]
                id2 = moja_ostrva_ids[j]
                
                # Proveri da li je ovaj par dovoljan za pobedu
                diff = abs(id1 - id2)
                dist_obod = min(diff + 1, (12 - diff) + 1)
                
                if dist_obod >= 7:
                    # Izračunaj cenu puta kroz tablu
                    cena = izracunaj_cenu_puta(tabla, koji_igrac, id1, id2)
                    if cena < min_poteza:
                        min_poteza = cena
                        # Ako nađemo 0 (već povezano), ne može bolje
                        if min_poteza == 0: return 0
        return min_poteza

    moj_min = nadji_min_do_pobede(igrac)
    njegov_min = nadji_min_do_pobede(protivnik)
    
    # 3. Formiranje ocene
    score = 0
    
    # Što meni manje fali, to bolje (nelinearno - fali 1 je mnogo bolje nego fali 2)
    if moj_min == 1: score += 5000
    elif moj_min == 2: score += 2000
    elif moj_min == 3: score += 800
    elif moj_min < 999: score += (20 - moj_min) * 10
    
    # Što njemu manje fali, to gore (PANIKA AKO MU FALI 1)
    if njegov_min == 1: score -= 20000 # OVO TERA AI DA BLOKIRA!
    elif njegov_min == 2: score -= 5000
    elif njegov_min == 3: score -= 1500
    elif njegov_min < 999: score -= (20 - njegov_min) * 15 # Malo više se plašimo njega
    
    # 4. Tie-breaker: Broj mojih kamenčića vs njegovih
    # (Da ne bi samo šetao levo desno kad je daleko od pobede)
    moji_k = sum(1 for v in tabla.stanje.values() if v == igrac)
    njegovi_k = sum(1 for v in tabla.stanje.values() if v == protivnik)
    score += moji_k * 5
    score -= njegovi_k * 5

    return score

def minimax_alpha_beta(stanje, dubina, alpha, beta, maximizing_player, igrac_za_procenu):
    """
    Minimax algoritam sa Alpha-Beta odsecanjem.
    """
    protivnik = CRVENI if igrac_za_procenu == ZELENI else ZELENI
    
    # Provera kraja igre pre isteka dubine
    win_ja, _ = stanje.proveri_kraj(igrac_za_procenu)
    if win_ja: return 100000 + dubina # Preferiraj bržu pobedu
    
    win_on, _ = stanje.proveri_kraj(protivnik)
    if win_on: return -100000 - dubina # Preferiraj sporiji poraz

    # Bazni slučaj: dostignuta dubina
    if dubina == 0:
        return proceni_stanje(stanje, igrac_za_procenu)

    potezi = formiraj_sve_moguce_poteze(stanje)
    # Ako je tabla puna (remi), mada se retko dešava
    if not potezi: return 0

    if maximizing_player:
        max_eval = -BESKONACNO
        for potez in potezi:
            novo_stanje = formiraj_novo_stanje(stanje, potez, igrac_za_procenu)
            eval = minimax_alpha_beta(novo_stanje, dubina - 1, alpha, beta, False, igrac_za_procenu)
            max_eval = max(max_eval, eval)
            alpha = max(alpha, eval)
            if beta <= alpha:
                break # Beta cutoff
        return max_eval
    else:
        min_eval = BESKONACNO
        for potez in potezi:
            novo_stanje = formiraj_novo_stanje(stanje, potez, protivnik)
            eval = minimax_alpha_beta(novo_stanje, dubina - 1, alpha, beta, True, igrac_za_procenu)
            min_eval = min(min_eval, eval)
            beta = min(beta, eval)
            if beta <= alpha:
                break # Alpha cutoff
        return min_eval

def izracunaj_najbolji_potez(tabla, igrac):
    """
    Wrapper funkcija koja poziva Minimax za trenutno stanje i vraća najbolji potez.
    """
    potezi = formiraj_sve_moguce_poteze(tabla)
    
    # Ako je prvi potez ili rani potezi, možemo uzeti nasumično centar da ne misli dugo
    if len(potezi) == len(tabla.stanje): # Prazna tabla
        import random
        return potezi[len(potezi)//2] # Vrati sredinu

    najbolji_potez = None
    najbolja_vrednost = -BESKONACNO
    alpha = -BESKONACNO
    beta = BESKONACNO
    
    # Limitiramo broj poteza u prvom nivou ako je tabla velika da ubrzamo odziv
    # (heuristika sortiranja poteza osigurava da prvo gledamo najbolje)
    broj_poteza_za_proveru = min(len(potezi), 20) 
    
    print(f"Računar ({igrac}) razmišlja (Dubina {MAX_DUBINA})...")
    
    for i in range(broj_poteza_za_proveru):
        potez = potezi[i]
        novo_stanje = formiraj_novo_stanje(tabla, potez, igrac)
        
        # Pozivamo Minimax (sledeći nivo je minimizing jer je protivnik na potezu)
        vrednost = minimax_alpha_beta(novo_stanje, MAX_DUBINA - 1, alpha, beta, False, igrac)
        
        if vrednost > najbolja_vrednost:
            najbolja_vrednost = vrednost
            najbolji_potez = potez
        
        alpha = max(alpha, najbolja_vrednost)
        
    return najbolji_potez


# ==========================================================
# GLAVNA KLASA (INTEGRACIJA SVEGA)
# ==========================================================
class IgraAtoll:
    def __init__(self):
        self.tabla = None
        self.trenutni_igrac = ZELENI
        self.tip_igre = '1' # '1' = PvP, '2' = PvPC
        self.racunar_igrac = None # Koju boju vodi racunar

    def konfigurisi_igru(self):
        print("=== KONFIGURACIJA IGRE ATOLL ===")
        
        # 1. Izbor protivnika
        while True:
            try:
                unos = input("Tip igre (1: Protiv prijatelja, 2: Protiv kompjutera): ")
                if unos in ['1', '2']: 
                    self.tip_igre = unos
                    break
            except: pass

        # 2. Veličina table
        while True:
            try:
                n = int(input("Unesite veličinu stranice table n (5-9, neparno): "))
                if 5 <= n <= 9 and n % 2 != 0:
                    self.tabla = AtollTabla(n)
                    break
                else: print("Veličina mora biti između 5 i 9 (neparna).")
            except ValueError: print("Unesite broj.")

        # 3. Ko igra prvi
        while True:
            unos = input("Ko igra prvi? (Z - Zeleni, C - Crveni): ").upper()
            if unos in ['Z', 'C']:
                self.trenutni_igrac = ZELENI if unos == 'Z' else CRVENI
                break
        
        # 4. Ako je protiv računara, koju boju želi čovek?
        if self.tip_igre == '2':
            # Ako je izabrano da Z igra prvi, pitamo čoveka šta on želi da bude
            # Mada je logičnije pitati coveka sta on zeli da bude, pa na osnovu toga
            # i ko igra prvi odrediti redosled. Ali pratimo tvoj tok.
            # Pretpostavimo: Ako čovek bira da Z igra prvi, a on je Z, on igra prvi.
            
            while True:
                unos_covek = input("Koju boju Vi želite? (Z/C): ").upper()
                if unos_covek in ['Z', 'C']:
                    covek_boja = ZELENI if unos_covek == 'Z' else CRVENI
                    # Racunar je suprotno
                    self.racunar_igrac = CRVENI if covek_boja == ZELENI else ZELENI
                    break

    def parsiraj_unos(self, unos_str):
        try:
            delovi = unos_str.strip().split()
            if len(delovi) != 2: return None

            p1, p2 = delovi[0], delovi[1]
            if p1.isdigit() and p2.isalpha(): broj, slovo = int(p1), p2.upper()
            elif p1.isalpha() and p2.isdigit(): slovo, broj = p1.upper(), int(p2)
            else: return None

            r = ord(slovo) - ord('A')
            if r < 0 or r >= self.tabla.velicina_matrice: return None
            
            n = self.tabla.n
            start_index = 1 if r <= n - 1 else r - (n - 1) + 1
            c = broj - start_index
            
            max_c = self.tabla.dohvati_broj_polja_i_offset(r)[0]
            if c < 0 or c >= max_c: return None
            return r, c
        except ValueError: return None

    def promeni_igraca(self):
        self.trenutni_igrac = CRVENI if self.trenutni_igrac == ZELENI else ZELENI

    def pokreni(self):
        self.konfigurisi_igru()
        print("\nIgra počinje!")

        while True:
            self.tabla.ispisi_tablu()
            
            simbol = self.trenutni_igrac
            ime = "ZELENI" if simbol == ZELENI else "CRVENI"

            # === LOGIKA ZA POTEZ ===
            potez_odigran = False
            
            # Da li je red na računara?
            je_red_racunara = (self.tip_igre == '2' and self.trenutni_igrac == self.racunar_igrac)

            if je_red_racunara:
                # --- POTEZ RAČUNARA ---
                potez = izracunaj_najbolji_potez(self.tabla, self.trenutni_igrac)
                
                if potez is None:
                    print("Računar nema više poteza. Kraj igre.")
                    break
                
                # Konverzija koordinata u format za ispis (opciono)
                # Samo primenimo potez
                self.tabla = formiraj_novo_stanje(self.tabla, potez, self.trenutni_igrac)
                print(f"Računar je odigrao potez.")
                potez_odigran = True

            else:
                # --- POTEZ ČOVEKA ---
                while not potez_odigran:
                    potez_str = input(f"Igrač {ime} ({simbol}), na potezu: ")
                    if potez_str.lower() in ['kraj', 'exit', 'q']:
                        return

                    koordinate = self.parsiraj_unos(potez_str)
                    if koordinate:
                        r, c = koordinate
                        validno, poruka = self.tabla.da_li_je_potez_moguc(r, c)

                        if validno:
                            self.tabla = formiraj_novo_stanje(self.tabla, (r, c), self.trenutni_igrac)
                            potez_odigran = True
                        else:
                            print(f"Greška: {poruka}")
                    else:
                        print("Neispravan potez!")

            # === PROVERA KRAJA NAKON POTEZA ===
            if potez_odigran:
                pobeda, duzina = self.tabla.proveri_kraj(self.trenutni_igrac)
                if pobeda:
                    self.tabla.ispisi_tablu()
                    print(f"\n==========================================")
                    print(f" POBEDA! Igrač {ime} je pobedio!")
                    print(f" Spojena ostrva sa obodnim putem dužine: {duzina} (>= 7)")
                    print(f"==========================================")
                    break
                
                self.promeni_igraca()


if __name__ == "__main__":
    # Parametri za AI se mogu podesiti ovde
    MAX_DUBINA = 3 # Dubina 3 je optimalna za brzinu/pamet u Pythonu
    BESKONACNO = float('inf')
    
    igra = IgraAtoll()
    igra.pokreni()