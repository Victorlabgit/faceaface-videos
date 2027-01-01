"""Relire une affirmation contre sa source AVANT de fabriquer la voix.

  python3 tools/verif_programme.py attal/securite "comparution" "10 ?000" "rétention"
  python3 tools/verif_programme.py https://lcp.fr/actualites/... "Zemmour" "Otan"

Avec « candidat/theme », la page lue est votons-2027.fr (une mesure par ligne, avec le site officiel d'où elle vient).
Themes : climat economie education europe immigration institutions sante securite.
Chaque mot cherché est une expression régulière. « ABSENT » = la source ne le dit pas : ne pas l'écrire.
La dernière ligne donne la provenance : un programme de 2022 ou de 2024 se dit avec sa date."""
import html, re, subprocess, sys

def texte(u):
    t = subprocess.run(["curl", "-sL", "--max-time", "25", "-A", "Mozilla/5.0", u], capture_output=True).stdout.decode("utf8", "ignore")
    liens = sorted(set(re.findall(r'href="(https?://[^"]+)"', t)))
    t = re.sub(r"<(script|style)[\s\S]*?</\1>", " ", t)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))), liens

def main(cible, mots):
    programme = not cible.startswith("http")
    u = "https://votons-2027.fr/candidats/%s/programme/%s" % tuple(cible.split("/")) if programme else cible
    t, liens = texte(u)
    print("##", u, len(t), "caractères")
    if programme:
        mesures = [re.sub(r"^\s*(Phare )?", "", x).strip() for x in re.split(r"(?:Phare )?Source ↗", t)][:-1]
        for m in mots:
            r = [x for x in mesures if re.search(m, x, re.I)]
            print(f"\n[{m}]", "ABSENT" if not r else "")
            for x in r[:3]: print("  -", x[-420:])
        p = re.search(r"\d+ mesure s citée s d'après ([^ ]+)", t)
        print("\nProvenance :", p.group(1) if p else "non trouvée", [l for l in liens if l.lower().endswith(".pdf")][:3])
    else:
        for m in mots:
            r = list(re.finditer(m, t, re.I))
            print(f"\n[{m}]", "ABSENT" if not r else "")
            for x in r[:3]: print("  …" + t[max(0, x.start() - 220):x.end() + 260] + "…")

if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2:])
