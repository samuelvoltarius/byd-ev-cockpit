"""Pflichtangaben der E-Control (Nutzungsbedingungen der Ladestellen-API, Punkt 3 c, d, e; gelesen 26.12.2026 auf
admin.ladestellen.at/#/api/terms-of-use). Logo und Wortlaute sind VORGEGEBEN: nicht umformulieren, nicht uebersetzen,
Logo nicht umfaerben. Der Link muss auf www.e-control.at zeigen. test_econtrol.py prueft den Wortlaut."""

QUELLE = "Datenquelle: E-Control"
HAFTUNG = (
    "Die Dateneingaben der angegebenen Standorte und Informationen werden ausschließlich durch die Betreiber "
    "der Ladepunkte direkt und selbst vorgenommen. Diese Betreiber haben die Möglichkeit, die Informationen "
    "tagesaktuell zu halten. Für die Richtigkeit, Vollständigkeit und Aktualität der von den Betreibern selbst "
    "vorgenommenen Angaben kann keine Haftung übernommen werden. Für Schäden, die sich aus fehlerhaften "
    "Inhalten oder Handlungen ergeben, welche im Vertrauen auf die Richtigkeit des Inhaltes gemacht wurden, "
    "übernimmt die E-Control keine Haftung")


def kasten(kennung):
    """Logo (auf weissem Grund), Quelle und Haftungstext; versteckt, bis ecKasten() Daten der E-Control meldet."""
    link = 'href="https://www.e-control.at" target=_blank rel=noopener'
    return ('<div id=%s lang=de style="display:none;margin:10px 2px 0;padding:10px 12px;border:1px solid rgba(95,214,230,.25);'
            'border-radius:12px;font-size:12px;line-height:1.5;color:var(--mut)">'
            '<a %s style="display:inline-block;background:#fff;border-radius:6px;padding:6px 8px;line-height:0;margin-bottom:8px">'
            '<img src="/static/e-control-logo.png" alt="E-Control" width=137 height=36 style="display:block"></a>'
            '<div><a %s style="color:inherit"><b>%s</b></a> (Ladestellen in Österreich)<br>%s.</div></div>'
            % (kennung, link, link, QUELLE, HAFTUNG))


# ecText: jede Schreibweise ("E-Control (AT)", "E-Control Ladestellenverzeichnis (live) (E-Control, ...)") -> Wortlaut
JS = r"""const EC_QUELLE='Datenquelle: E-Control';
function ecText(t){return String(t||'').replace(/(?:Datenquelle: )?E-Control(?: Ladestellenverzeichnis)?(?: \((?:live|AT|Österreich)\))?(?: \(E-Control[^)]*\))?/g,EC_QUELLE);}
function ecHat(t){return /E-Control/.test(String(t||''));}
function ecKasten(id,an){const e=document.getElementById(id);if(e)e.style.display=an?'block':'none';}
"""
