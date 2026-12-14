"""The daily Reels machine for @FlatFrameDocs - Abhishek & Vidhi, a (fictional) Hinglish couple.
Written language-first: every line is authored as Hinglish dialogue, twice: what the voice SAYS (Devanagari, so the Hindi
voices pronounce it - English words written as said) and what the screen SHOWS (Roman Hinglish subtitle). Then directed.

  python3 tools/content.py calendar 2026-12-06 2026-12-20               # content/<date>/NN_<episode>_<outfit>.hi.script.json
  python3 tools/content.py one aunty_sawaal 2026-12-04                     # one reel, printed
  python3 tools/content.py list                                            # every episode

Two kinds of episode, alternating every day:
  shaadi gossip  the two of them as GUESTS at somebody's wedding (mehendi / sangeet / day wedding outfits, the drawn
                 palace sets + guests): the aunty's question, "khana kab khulega", the same-lehenga emergency...
  bf / gf        date-life banter in the restaurant / cinema / boutique (casual looks): first message, late replies,
                 "ek bite doge?", who says sorry, rapid fire... (+ "dream" episodes where they imagine their own wedding)
Every reel: hook card in the first 2 s, a punchline, a sweet beat or a reveal, a CTA aimed at a person, and the
page's end card (data/brand.json). Beat seconds come from the length of the spoken line.
"""
import argparse
import datetime as dt
import hashlib
import itertools
import json
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load, write_json  # noqa: E402
import hinglish  # noqa: E402

START = dt.date(2026, 12, 4)
# reels a day, from a date on. A change never skips or repeats an episode: the posting order runs on from where the
# day before stopped. Post times (India): .github/workflows/post.yml.
PER_DAY = [(START, 2), (dt.date(2026, 12, 6), 7), (dt.date(2026, 12, 9), 10),      # owner, 8 Dec 2026: 10 a day
           (dt.date(2026, 12, 14), 4)]                                                # owner, 14 Dec 2026: 4 a night
POST_TIMES = "21:30, 22:40, 23:50 and 01:00 (a festival week with more reels: every 35 min)"   # owner, 14 Dec 2026
# reels of the order posted on top of a day's plan (owner, 8 Dec 2026: the 7 rendered for 9 Dec went out that evening,
# 5 min apart - their release is now "early-2026-12-09"). The order goes on after them: nothing repeats, nothing is skipped.
EARLY = {dt.date(2026, 12, 8): 7}

AK = re.compile(r"[अ-औक-हक़-य़]")
PAUSE = re.compile(r"[,।?!…:]")


def secs(dev, lo=1.8):
    """beat length from the spoken line: ~0.17 s per akshara + pauses at 1.1x voice speed, plus lead-in and a breath"""
    ak = len(AK.findall(dev))
    pauses = max(0, len(PAUSE.findall(dev)) - 1)
    return max(lo, round((0.185 * ak + 0.18 * pauses) / 1.1 + 0.75, 1))


def S(who, rom, dev, ex="smile", ox="smile", m="talk", o="idle", tag=None, lo=1.8, **kw):
    """one spoken beat: `rom` = the subtitle on screen (Roman Hinglish), `dev` = what the voice says (Devanagari)"""
    other = "abhishek" if who == "vidhi" else "vidhi"
    b = dict(rom=rom, dev=dev, speaker=who, expr={who: ex, other: ox}, tag=tag, lo=lo, **kw)
    if not kw.get("duet"):
        b["motion"] = {who: m, other: o}
    return b


def V(rom, dev, ex="smile", ox="smile", **kw):
    return S("vidhi", rom, dev, ex, ox, **kw)


def A(rom, dev, ex="smile", ox="smile", **kw):
    return S("abhishek", rom, dev, ex, ox, **kw)


def btn(who, rom, dev, ex="laugh", ox="smile", **kw):
    """the button: one tiny gag AFTER the CTA (the end card rides on top of it) - the laugh that makes people replay"""
    kw.setdefault("m", "talk")
    kw.setdefault("o", "laugh_bounce")
    return S(who, rom, dev, ex, ox, tag="button", button=True, lo=1.8, **kw)


AD_EVERY = 4                       # owner, 14 Dec 2026: the "DM ORDER" pitch on 1 reel in 4, not on every reel
AD_FROM = dt.date(2026, 12, 15)    # 14 Dec and before were rendered with it on every reel


def has_ad(day, k):
    """does reel k of `day` close on the order pitch? 1 in 4 from 15 Dec: the night's 4th (01:00), on a 7-reel festival
    night the 4th too. The other 3 end on their own last line (the CTA question or the button gag) - no ad, no card."""
    return day < AD_FROM or k % AD_EVERY == 0


def pitch(video_id, gentle=False):
    """the order pitch that closes 1 reel in 4 (has_ad; data/brand.json pitch): one of them says it to the viewer, pointing at
    the lens, hands free; the end card with the DM line is on screen from this beat. Quiet / devotional reels get a
    soft line with folded hands."""
    cfg = load("brand")["pitch"]
    opts = cfg["gentle" if gentle else "lines"]
    p = opts[int(hashlib.md5(("pitch-" + video_id).encode()).hexdigest(), 16) % len(opts)]
    m, o = ("namaste", "namaste") if gentle else ("point_cam", "idle")
    b = S(p["who"], p["rom"], hinglish.to_dev(p["rom"]), "happy", "smile", m=m, o=o, tag="pitch", lo=2.6, card="pitch",
          hold={"vidhi": None, "abhishek": None})
    return b


def ev_set(e, k=0):
    sets = load("sets")["look_sets"][e]
    return sets[k % len(sets)]


def cta(who, rom, dev, card_text, fx, seated=False, **kw):
    kw.setdefault("shot", "two_shot")
    if seated:
        return S(who, rom, dev, "happy", "love", m="talk", o="sway", tag="cta", lo=3.0, card="cta",
                 card_text=card_text, fx=fx, **kw)
    return S(who, rom, dev, "happy", "love", tag="cta", lo=3.0, card="cta", card_text=card_text, fx=fx,
             duet=kw.pop("duet", "heart"), **kw)




# ============================================================================================ episodes
# Every episode is a tiny Hinglish sitcom scene between Abhishek (A) and Vidhi (V). ex / ox = the speaker's / the
# listener's face. tag: punch (crash zoom on the punchline), sweet (soft two-shot + hearts), reveal, cta.
# KIND "bfgf" = date life in the restaurant / cinema / boutique (casual looks C1/C2) or game day (E1);
# KIND "shaadi" = the two of them as GUESTS at somebody's wedding, gossiping (E2 mehendi, E3 sangeet, E4 day wedding);
# "dream" = they imagine their own wedding (E5 only here).

# ---------------------------------------------------------------- shaadi gossip (wedding guests)
def ep_aunty_sawaal(e, seated):
    return [V("Abhishek, alert! Woh aunty humari taraf aa rahi hain.", "अभिषेक, अलर्ट! वो आंटी हमारी तरफ़ आ रही हैं।", "surprised", "surprised",
              card="hook", card_text="Har shaadi mein woh ek aunty…"),
            A("Kaun? Jo har shaadi mein ek hi sawaal poochti hain?", "कौन? जो हर शादी में एक ही सवाल पूछती हैं?", "playful", "teasing"),
            V("Haan. 'Tum dono kab shaadi kar rahe ho?'", "हाँ। तुम दोनों कब शादी कर रहे हो?", "teasing", "shy", tag="punch"),
            A("Plan ready hai. Main bolunga, 'Aunty, pehle khana toh khulwa do.'", "प्लान रेडी है। मैं बोलूँगा, आंटी, पहले खाना तो खुलवा दो।",
              "proud", "laugh", o="laugh_bounce"),
            V("Aur agar poocha, 'Beta, salary kitni hai?'", "और अगर पूछा, बेटा, सैलरी कितनी है?", "surprised", "surprised"),
            A("Toh hum dance floor pe bhaag jaayenge!", "तो हम डांस फ्लोर पे भाग जाएँगे!", "excited", "laugh", duet="bollywood_hook",
              shot="wide", move="orbit", fx=["speed_lines"], crowd_focus="sharp", lo=3.4),
            cta("vidhi", "Tumhari shaadi wali aunty ka favourite sawaal? Comment karo!", "तुम्हारी शादी वाली आंटी का फ़ेवरेट सवाल? कमेंट करो!",
                "Comment: aunty ka sawaal?", ["confetti"])]


def ep_khana_kab(e, seated):
    return [A("Vidhi, khana kab khulega?", "विधि, खाना कब खुलेगा?", "pout", "surprised", card="hook", card_text="Shaadi ka asli sawaal"),
            V("Abhi toh mehendi shuru hui hai!", "अभी तो मेहंदी शुरू हुई है!", "surprised", "pout"),
            A("Starter ki smell aa rahi hai. Main jaa raha hoon.", "स्टार्टर की स्मेल आ रही है। मैं जा रहा हूँ।", "determined", "surprised",
              shot="insert", insert="food_cart", move="push_in"),
            V("Tum shaadi mein khana khaane aaye ho?", "तुम शादी में खाना खाने आए हो?", "teasing", "shy"),
            A("Aur log kis liye aate hain?", "और लोग किस लिए आते हैं?", "playful", "laugh", o="laugh_bounce", tag="punch"),
            V("Theek hai… mere liye bhi ek plate.", "ठीक है… मेरे लिए भी एक प्लेट।", "laugh", "happy", m="shrug"),
            cta("abhishek", "Shaadi mein tum kis liye jaate ho? Comment karo!", "शादी में तुम किस लिए जाते हो? कमेंट करो!",
                "Khana ya dance?", ["confetti"])]


def ep_same_lehenga(e, seated):
    return [V("Ruko! Us ladki ne bhi bilkul mera wala lehenga pehna hai!", "रुको! उस लड़की ने भी बिल्कुल मेरा वाला लहंगा पहना है!",
              "surprised", "surprised", card="hook", card_text="Same outfit emergency!"),
            A("Kaun si? Mujhe toh sirf tum dikh rahi ho.", "कौन सी? मुझे तो सिर्फ़ तुम दिख रही हो।", "love", "shy", tag="sweet"),
            V("Bahut smart. Par sach batao.", "बहुत स्मार्ट। पर सच बताओ।", "teasing", "proud"),
            A("Sach? Tum usse dus guna achhi lag rahi ho.", "सच? तुम उससे दस गुना अच्छी लग रही हो।", "proud", "shy"),
            V("Ye line kahan se seekhi?", "ये लाइन कहाँ से सीखी?", "playful", "shy", tag="punch"),
            A("Instagram reels se.", "इंस्टाग्राम रील्स से।", "shy", "laugh", m="shrug", o="laugh_bounce"),
            cta("vidhi", "Shaadi mein same outfit wala scene hua hai? Comment karo!", "शादी में सेम आउटफ़िट वाला सीन हुआ है? कमेंट करो!",
                "Same outfit scene?", ["petal_shower"])]


def ep_uncle_step(e, seated):
    return [V("Dekho, woh uncle phir dance floor pe aa gaye.", "देखो, वो अंकल फिर डांस फ्लोर पे आ गए।", "teasing", "surprised",
              card="hook", card_text="Har sangeet mein woh uncle…"),
            A("Har shaadi mein ek hi step karte hain.", "हर शादी में एक ही स्टेप करते हैं।", "laugh", "laugh"),
            V("Haan, yahi wala.", "हाँ, यही वाला।", "laugh", "laugh", m="retro_twist", o="laugh_bounce", shot="medium", lo=2.6),
            A("Ruko… ye toh mera bhi step hai.", "रुको… ये तो मेरा भी स्टेप है।", "surprised", "teasing", tag="punch"),
            V("Matlab tum bhi uncle ho?", "मतलब तुम भी अंकल हो?", "teasing", "shy", o="facepalm", tag="punch"),
            A("Chalo, dono uncle-aunty dance karte hain!", "चलो, दोनों अंकल-आंटी डांस करते हैं!", "excited", "laugh", duet="twist",
              shot="wide", move="orbit", fx=["sparkle_burst"], crowd_focus="sharp", lo=3.4),
            cta("vidhi", "Us uncle ko tag karo!", "उस अंकल को टैग करो!", "Uss uncle ko tag karo", ["sparkle_burst"])]


def ep_dulha_late(e, seated):
    return [V("Dulha ek ghante se late hai.", "दूल्हा एक घंटे से लेट है।", "pout", "surprised", card="hook", card_text="Dulha abhi tak nahi aaya…"),
            A("Baraat wale gate pe hi naach rahe hain.", "बारात वाले गेट पे ही नाच रहे हैं।", "laugh", "laugh", m="bhangra_shoulders"),
            V("Hamari shaadi mein tum aise late mat aana.", "हमारी शादी में तुम ऐसे लेट मत आना।", "determined", "surprised", m="challenge_point"),
            A("Main? Bilkul time pe aaunga.", "मैं? बिल्कुल टाइम पे आऊँगा।", "proud", "teasing"),
            V("Tum toh date pe bhi bees minute late aate ho.", "तुम तो डेट पे भी बीस मिनट लेट आते हो।", "teasing", "shy", o="facepalm", tag="punch"),
            A("Woh… traffic tha.", "वो… ट्रैफ़िक था।", "shy", "laugh", m="shrug", o="laugh_bounce", lo=2.0),
            cta("vidhi", "Tumhara partner kitna late aata hai? Comment karo!", "तुम्हारा पार्टनर कितना लेट आता है? कमेंट करो!",
                "Late wala partner?", ["petal_shower"])]


def ep_rishta_gossip(e, seated):
    return [V("Pata hai? Woh dono kab se ek doosre ko dekh rahe hain.", "पता है? वो दोनों कब से एक दूसरे को देख रहे हैं।", "teasing", "surprised",
              m="whisper", card="hook", card_text="Shaadi ki asli gossip"),
            A("Kaun dono?", "कौन दोनों?", "surprised", "teasing", lo=1.6),
            V("Ladke wala cousin aur ladki wali dost.", "लड़के वाला कज़िन और लड़की वाली दोस्त।", "teasing", "surprised", m="whisper"),
            A("Matlab agli shaadi unki pakki.", "मतलब अगली शादी उनकी पक्की।", "laugh", "laugh", tag="punch"),
            V("Aur hum? Hum toh bas gossip karenge.", "और हम? हम तो बस गॉसिप करेंगे।", "wink", "happy"),
            A("Aur khaana khaayenge.", "और खाना खाएँगे।", "happy", "laugh", m="shrug"),
            cta("vidhi", "Shaadi mein kaunsi gossip sabse pehle failti hai? Comment karo!", "शादी में कौन सी गॉसिप सबसे पहले फैलती है? कमेंट करो!",
                "Sabse fast gossip?", ["sparkle_burst"])]


def ep_photographer(e, seated):
    return [A("Photographer sirf dulha-dulhan ki photo le raha hai.", "फ़ोटोग्राफ़र सिर्फ़ दूल्हा-दुल्हन की फ़ोटो ले रहा है।", "pout", "smile",
              card="hook", card_text="Photo chahiye? Plan B"),
            V("Toh? Hum mehmaan hain.", "तो? हम मेहमान हैं।", "smile", "pout"),
            A("Vidhi, mehmaan ki bhi feelings hoti hain. Aur outfit bhi.", "विधि, मेहमान की भी फ़ीलिंग्स होती हैं। और आउटफ़िट भी।",
              "pout", "laugh", m="shrug"),
            V("Phir kya plan hai, Abhishek?", "फिर क्या प्लान है, अभिषेक?", "teasing", "proud"),
            A("Hum bhi pose kar lete hain. Kya pata galti se aa jaayein.", "हम भी पोज़ कर लेते हैं। क्या पता गलती से आ जाएँ।", "playful", "laugh"),
            V("Ye kaun sa pose hai?", "ये कौन सा पोज़ है?", "laugh", "proud", duet="pose", shot="two_shot", move="push_in", lo=2.6),
            A("Album ke cover wala.", "एल्बम के कवर वाला।", "proud", "laugh", tag="punch"),
            V("Photographer ne camera neeche kar diya.", "फ़ोटोग्राफ़र ने कैमरा नीचे कर दिया।", "surprised", "proud", m="point_cam"),
            A("Matlab photo ho gayi!", "मतलब फ़ोटो हो गई!", "excited", "laugh", o="facepalm", tag="punch"),
            cta("vidhi", "Shaadi mein photo-bomb kiya hai kabhi? Comment karo!", "शादी में फ़ोटो-बॉम्ब किया है कभी? कमेंट करो!",
                "Photo-bomb kiya hai?", ["confetti"]),
            btn("abhishek", "Cover pe milte hain!", "कवर पे मिलते हैं!", "wink", "laugh")]


def ep_shopping_bags(e, seated):
    return [A("Vidhi, ye kitne shopping bags hain?", "विधि, ये कितने शॉपिंग बैग्स हैं?", "surprised", "proud",
              card="hook", card_text="Ek shaadi, gyarah bags"),
            V("Sirf zaroori cheezein, Abhishek.", "सिर्फ़ ज़रूरी चीज़ें, अभिषेक।", "proud", "surprised"),
            A("Gyarah bags?", "ग्यारह बैग्स?", "surprised", "smile", shot="insert", insert="bags", tag="punch", lo=2.0),
            V("Ek shaadi, teen function. Hisaab lagao.", "एक शादी, तीन फंक्शन। हिसाब लगाओ।", "teasing", "shy"),
            A("Teen function mein gyarah kaise?", "तीन फंक्शन में ग्यारह कैसे?", "surprised", "teasing", m="think"),
            V("Mehendi ke do, sangeet ke teen, shaadi ke chaar.", "मेहंदी के दो, संगीत के तीन, शादी के चार।", "proud", "surprised"),
            A("Aur baaki do?", "और बाक़ी दो?", "teasing", "proud", lo=1.6),
            V("Agar mood badal gaya toh.", "अगर मूड बदल गया तो।", "wink", "surprised", tag="punch"),
            A("Aur mere liye?", "और मेरे लिए?", "pout", "wink", lo=1.6),
            V("Tumhare liye… ye ek bag.", "तुम्हारे लिए… ये एक बैग।", "wink", "shy", o="facepalm", tag="punch"),
            cta("abhishek", "Ek shaadi ke liye tum kitne outfits lete ho? Comment karo!", "एक शादी के लिए तुम कितने आउटफ़िट्स लेते हो? कमेंट करो!",
                "Kitne outfits?", ["hearts"], seated),
            btn("vidhi", "Aur haan, bill tumhare naam pe hai.", "और हाँ, बिल तुम्हारे नाम पे है।", "wink", "surprised", o="facepalm")]


def ep_sangeet_step(e, seated):
    return [V("Abhishek, sangeet mein hamara couple dance hai.", "अभिषेक, संगीत में हमारा कपल डांस है।", "teasing", "proud",
              card="hook", card_text="Couple dance update"),
            A("Haan! Maine ek step seekh liya.", "हाँ! मैंने एक स्टेप सीख लिया।", "proud", "surprised"),
            V("Sirf ek?", "सिर्फ़ एक?", "surprised", "proud", lo=1.6, tag="punch"),
            A("Ek hi. Par full confidence ke saath.", "एक ही। पर फुल कॉन्फिडेंस के साथ।", "determined", "pout"),
            V("Gaana teen minute ka hai.", "गाना तीन मिनट का है।", "surprised", "determined"),
            A("Toh step teen minute chalega.", "तो स्टेप तीन मिनट चलेगा।", "proud", "laugh", tag="punch"),
            A("Dekho!", "देखो!", "excited", "laugh", m="bhangra_shoulders", o="laugh_bounce", shot="wide", move="orbit",
              fx=["speed_lines"], lo=3.2),
            V("Okay… ye toh chalega!", "ओके… ये तो चलेगा!", "laugh", "proud", m="clap"),
            A("Ab tumhara step dikhao, Vidhi.", "अब तुम्हारा स्टेप दिखाओ, विधि।", "teasing", "proud"),
            V("Mera? Main toh choreographer hoon.", "मेरा? मैं तो कोरियोग्राफ़र हूँ।", "proud", "surprised", tag="punch"),
            cta("vidhi", "Apne dance partner ko tag karo!", "अपने डांस पार्टनर को टैग करो!", "Dance partner ko tag karo",
                ["sparkle_burst"], duet="bollywood_hook"),
            btn("abhishek", "Update: doosra step bhi aa gaya!", "अपडेट: दूसरा स्टेप भी आ गया!", "excited", "laugh", m="thumka")]


def ep_dream_shaadi(e, seated):
    return [V("Socho, hamari shaadi kaisi hogi?", "सोचो, हमारी शादी कैसी होगी?", "love", "smile", card="hook", card_text="Hamari dream shaadi…"),
            A("Simple. Chhoti si.", "सिंपल। छोटी सी।", "smile", "teasing"),
            V("Haan. Bas teen sau log.", "हाँ। बस तीन सौ लोग।", "teasing", "surprised"),
            A("Teen sau?!", "तीन सौ?!", "surprised", "wink", tag="punch", lo=1.6),
            V("Aur main aisi dikhungi.", "और मैं ऐसी दिखूँगी।", "love", "surprised", tag="reveal", card="reveal", card_text="Dream look",
              set="mandap", duet="twirl", slowmo=0.6, fx=["sparkle_burst"], crowd_focus="sharp", shot="low_hero", move="arc_reveal",
              trans="spin", lo=3.6),
            A("…Teen sau kam hain.", "…तीन सौ कम हैं।", "love", "shy", tag="sweet"),
            cta("vidhi", "Tumhari dream shaadi mein kitne log? Comment karo!", "तुम्हारी ड्रीम शादी में कितने लोग? कमेंट करो!",
                "Kitne log?", ["fireworks"])]


# ---------------------------------------------------------------- bf / gf
def ep_pehla_message(e, seated):
    return [V("Abhishek, sach batao. Pehla message kisne kiya tha?", "अभिषेक, सच बताओ। पहला मैसेज किसने किया था?", "teasing", "shy",
              card="hook", card_text="Pehla message kisne kiya?"),
            A("Tumne. Obviously.", "तुमने। ऑब्वियसली।", "playful", "surprised", m="shrug"),
            V("Maine sirf 'Hi' likha tha!", "मैंने सिर्फ़ हाय लिखा था!", "surprised", "playful", tag="punch"),
            A("Aur maine teen ghante soch ke 'Hello' likha.", "और मैंने तीन घंटे सोच के हेलो लिखा।", "shy", "surprised", m="think"),
            V("Teen ghante? Ek Hello ke liye?", "तीन घंटे? एक हेलो के लिए?", "laugh", "shy", m="laugh_bounce", tag="punch"),
            A("Haan. Aur dekho… ab hum saath hain.", "हाँ। और देखो… अब हम साथ हैं।", "proud", "love", tag="sweet"),
            cta("vidhi", "Tumhari jodi mein pehla message kisne kiya? Comment karo!", "तुम्हारी जोड़ी में पहला मैसेज किसने किया? कमेंट करो!",
                "Comment: pehla message kisne?", ["hearts"], seated)]


def ep_late_reply(e, seated):
    return [V("Online the. Reply kyun nahi kiya?", "ऑनलाइन थे। रिप्लाई क्यों नहीं किया?", "pout", "surprised",
              card="hook", card_text="Online the… reply kyun nahi?"),
            A("Main reply hi toh likh raha tha!", "मैं रिप्लाई ही तो लिख रहा था!", "surprised", "pout", m="shrug"),
            V("Bees minute tak?", "बीस मिनट तक?", "determined", "shy", move="dutch"),
            A("Vidhi, perfect reply mein time lagta hai.", "विधि, परफेक्ट रिप्लाई में टाइम लगता है।", "proud", "pout"),
            V("Aur aaya kya? 'Hmm.'", "और आया क्या? हम्म।", "teasing", "shy", tag="punch"),
            A("Wo 'Hmm' bahut soch samajh ke tha!", "वो हम्म बहुत सोच-समझ के था!", "laugh", "laugh", o="laugh_bounce"),
            cta("vidhi", "Us dost ko tag karo jo sirf 'Hmm' bhejta hai!", "उस दोस्त को टैग करो जो सिर्फ़ हम्म भेजता है!",
                "Tag karo 'Hmm' wale ko", ["hearts"], seated)]


def ep_contact_name(e, seated):
    return [V("Tumhare phone mein mera naam kya save hai?", "तुम्हारे फ़ोन में मेरा नाम क्या सेव है?", "teasing", "shy",
              card="hook", card_text="Phone mein naam kya hai?"),
            A("Kuch nahi… bas Vidhi.", "कुछ नहीं… बस विधि।", "shy", "teasing"),
            V("Phone dikhao.", "फ़ोन दिखाओ।", "determined", "shy", tag="punch", lo=1.6),
            A("Achha theek hai… Boss.", "अच्छा ठीक है… बॉस।", "shy", "proud", m="shrug"),
            V("Bilkul sahi save kiya hai.", "बिल्कुल सही सेव किया है।", "proud", "laugh"),
            A("Aur tumhare phone mein mera?", "और तुम्हारे फ़ोन में मेरा?", "teasing", "shy"),
            V("Wo… secret hai.", "वो… सीक्रेट है।", "wink", "pout", m="whisper", tag="sweet"),
            cta("vidhi", "Comment karo, tumhare phone mein unka naam kya hai!", "कमेंट करो, तुम्हारे फ़ोन में उनका नाम क्या है!",
                "Unka naam kya save hai?", ["hearts"], seated)]


def ep_bite(e, seated):
    return [V("Ek bite doge?", "एक बाइट दोगे?", "smile", "surprised", card="hook", card_text="Ek bite doge?"),
            A("Tumne toh kaha tha bhookh nahi hai.", "तुमने तो कहा था भूख नहीं है।", "surprised", "teasing"),
            V("Haan, par tumhara dekh ke lag gayi.", "हाँ, पर तुम्हारा देख के लग गई।", "teasing", "pout"),
            A("Har baar yahi hota hai.", "हर बार यही होता है।", "shy", "wink", m="facepalm"),
            V("Isiliye main kabhi order nahi karti.", "इसीलिए मैं कभी ऑर्डर नहीं करती।", "wink", "surprised", tag="punch"),
            A("Agli baar do order karunga.", "अगली बार दो ऑर्डर करूँगा।", "proud", "teasing"),
            V("Phir dono se ek-ek bite.", "फिर दोनों से एक-एक बाइट।", "laugh", "laugh", tag="punch"),
            cta("abhishek", "Tag karo jo tumhara khana kha jaata hai!", "टैग करो जो तुम्हारा खाना खा जाता है!",
                "Khana chor ko tag karo", ["hearts"], seated)]


def ep_photo(e, seated):
    return [V("Ek achhi si photo lo na.", "एक अच्छी सी फ़ोटो लो ना।", "smile", "proud", card="hook", card_text="Boyfriend wali photo"),
            A("Le li! Dekho.", "ले ली! देखो।", "proud", "smile", lo=1.8),
            V("Isme sirf mera maatha dikh raha hai!", "इसमें सिर्फ़ मेरा माथा दिख रहा है!", "surprised", "shy", tag="punch"),
            A("Artistic hai. Close-up.", "आर्टिस्टिक है। क्लोज़-अप।", "playful", "pout", m="shrug"),
            V("Agli baar tum bas pose karna. Photo main lungi.", "अगली बार तुम बस पोज़ करना। फ़ोटो मैं लूँगी।", "teasing", "shy"),
            A("Deal. Pose toh mera kamaal ka hai.", "डील। पोज़ तो मेरा कमाल का है।", "proud", "laugh", m="point_cam", o="laugh_bounce"),
            cta("vidhi", "Us dost ko bhejo jo aisi photo kheenchta hai!", "उस दोस्त को भेजो जो ऐसी फ़ोटो खींचता है!",
                "Aisi photo wale ko bhejo", ["hearts"], seated)]


def ep_sorry(e, seated):
    return [V("Ladai ke baad sorry hamesha kaun bolta hai?", "लड़ाई के बाद सॉरी हमेशा कौन बोलता है?", "teasing", "shy",
              card="hook", card_text="Sorry kaun bolta hai?"),
            A("Main.", "मैं।", "shy", "teasing", lo=1.6),
            V("Aur galti kiski hoti hai?", "और गलती किसकी होती है?", "teasing", "shy"),
            A("Wo bhi… meri.", "वो भी… मेरी।", "shy", "laugh", m="facepalm", tag="punch", lo=2.0),
            V("Kal wali ladai yaad hai, Abhishek?", "कल वाली लड़ाई याद है, अभिषेक?", "teasing", "shy"),
            A("Haan, Vidhi. Tumne mera popcorn khaya tha.", "हाँ, विधि। तुमने मेरा पॉपकॉर्न खाया था।", "pout", "teasing", o="eat_popcorn"),
            V("Toh sorry kisne bola?", "तो सॉरी किसने बोला?", "teasing", "pout"),
            A("Maine. Popcorn bhi maine hi dilaya.", "मैंने। पॉपकॉर्न भी मैंने ही दिलाया।", "shy", "laugh", m="shrug", tag="punch"),
            V("Isiliye toh tumse pyaar hai.", "इसीलिए तो तुमसे प्यार है।", "love", "surprised", tag="sweet"),
            A("Ye compliment tha na?", "ये कॉम्प्लिमेंट था ना?", "surprised", "laugh", o="laugh_bounce"),
            cta("vidhi", "Tumhari jodi mein sorry kaun bolta hai? Comment karo!", "तुम्हारी जोड़ी में सॉरी कौन बोलता है? कमेंट करो!",
                "Comment: sorry kaun bolta hai?", ["hearts"], seated),
            btn("vidhi", "Popcorn khatam. Sorry bolo!", "पॉपकॉर्न ख़त्म। सॉरी बोलो!", "teasing", "surprised", o="facepalm")]


def ep_movie_night(e, seated):
    return [V("Movie mein pehle kaun soyega?", "मूवी में पहले कौन सोएगा?", "teasing", "playful", card="question", card_text="Kaun zyada…?"),
            A("Main. Popcorn ke baad.", "मैं। पॉपकॉर्न के बाद।", "shy", "laugh", o="eat_popcorn"),
            V("Aur sad scene pe rone wala kaun?", "और सैड सीन पे रोने वाला कौन?", "teasing", "shy"),
            A("Tum.", "तुम।", "playful", "pout", tag="punch", lo=1.5),
            V("Aur phir chupke se aansu ponchne wala?", "और फिर चुपके से आँसू पोंछने वाला?", "love", "shy"),
            A("…Woh bhi main.", "…वो भी मैं।", "love", "love", tag="sweet", lo=2.4),
            cta("vidhi", "Apni jodi ke saath ye game khelo, tag karo!", "अपनी जोड़ी के साथ ये गेम खेलो, टैग करो!",
                "Apni jodi ko tag karo", ["hearts"], seated)]


def ep_trip(e, seated):
    return [A("Agla trip? Pahaad. Thand, chai, sukoon.", "अगला ट्रिप? पहाड़। ठंड, चाय, सुकून।", "happy", "pout",
              card="hook", card_text="Pahaad ya beach?"),
            V("Beach. Dhoop, samundar, photos.", "बीच। धूप, समंदर, फ़ोटोज़।", "determined", "surprised"),
            A("Toss karte hain.", "टॉस करते हैं।", "playful", "smile"),
            V("Heads beach, tails bhi beach.", "हेड्स बीच, टेल्स भी बीच।", "wink", "surprised", tag="punch"),
            A("Dekha? Isko kehte hain relationship.", "देखा? इसको कहते हैं रिलेशनशिप।", "laugh", "laugh", o="laugh_bounce"),
            cta("vidhi", "Tum kya choose karoge? Pahaad ya beach? Comment karo!", "तुम क्या चूज़ करोगे? पहाड़ या बीच? कमेंट करो!",
                "Pahaad ya beach?", ["hearts"], seated)]


def ep_pehli_nazar(e, seated):
    return [V("Pehli baar mujhe dekha, toh kya socha tha?", "पहली बार मुझे देखा, तो क्या सोचा था?", "smile", "shy",
              card="hook", card_text="Pehli nazar mein…"),
            A("Socha… ye bahut serious lagti hai.", "सोचा… ये बहुत सीरियस लगती है।", "shy", "pout"),
            V("Aur ab?", "और अब?", "pout", "smile", lo=1.6),
            A("Ab pata hai. Serious hai… par meri hai.", "अब पता है। सीरियस है… पर मेरी है।", "love", "shy", tag="sweet"),
            V("Bas bas. Camera chal raha hai.", "बस बस। कैमरा चल रहा है।", "shy", "love", m="shy_smile"),
            cta("abhishek", "Jodi goals? Save karo!", "जोड़ी गोल्स? सेव करो!", "Save karo", ["hearts"], seated)]


def ep_planner(e, seated):
    return [V("Kal ka plan: aath baje uthna, nau baje gym, das baje brunch…", "कल का प्लान: आठ बजे उठना, नौ बजे जिम, दस बजे ब्रंच…",
              "determined", "surprised", card="hook", card_text="Planner vs chill"),
            A("Aur mera kaam?", "और मेरा काम?", "surprised", "teasing", lo=1.6),
            V("Tumhara? Bas time pe aana.", "तुम्हारा? बस टाइम पे आना।", "teasing", "shy"),
            A("Yahi toh sabse mushkil hai.", "यही तो सबसे मुश्किल है।", "shy", "laugh", m="facepalm", tag="punch"),
            V("Isiliye teen alarm lagaye hain. Tumhare phone mein.", "इसीलिए तीन अलार्म लगाए हैं। तुम्हारे फ़ोन में।", "wink", "surprised"),
            cta("abhishek", "Apne planner dost ko tag karo!", "अपने प्लानर दोस्त को टैग करो!", "Planner dost ko tag karo",
                ["hearts"], seated)]


def ep_rapid_fire(e, seated):
    return [V("Rapid fire! Chai ya coffee?", "रैपिड फ़ायर! चाय या कॉफ़ी?", "excited", "smile", card="hook", card_text="Rapid fire!"),
            A("Dono, agar tum banao.", "दोनों, अगर तुम बनाओ।", "wink", "shy"),
            V("Bollywood ya Punjabi?", "बॉलीवुड या पंजाबी?", "playful", "smile", lo=1.8),
            A("Jo tum bolo.", "जो तुम बोलो।", "smile", "proud", lo=1.6),
            V("Sabse favourite date?", "सबसे फ़ेवरेट डेट?", "teasing", "smile", lo=1.8),
            A("Jo abhi chal rahi hai.", "जो अभी चल रही है।", "love", "shy", tag="sweet", lo=2.2),
            V("Bahut smart ho rahe ho.", "बहुत स्मार्ट हो रहे हो।", "shy", "proud", m="shy_smile"),
            cta("abhishek", "Tum kya chunoge? Comment karo!", "तुम क्या चुनोगे? कमेंट करो!", "Tum kya chunoge?", ["hearts"], seated)]


def ep_zyada_pyaar(e, seated):
    return [V("Sach batao, zyada pyaar kaun karta hai?", "सच बताओ, ज़्यादा प्यार कौन करता है?", "teasing", "proud",
              card="hook", card_text="Zyada pyaar kaun karta hai?"),
            A("Main. Saboot hai.", "मैं। सबूत है।", "proud", "surprised"),
            V("Kya saboot?", "क्या सबूत?", "determined", "proud", lo=1.6),
            A("Tumhare saath saintaalis outfit trial dekhe. Bina soye.", "तुम्हारे साथ सैंतालीस आउटफ़िट ट्रायल देखे। बिना सोए।",
              "playful", "laugh", tag="punch"),
            V("Theek hai… jeet gaye.", "ठीक है… जीत गए।", "love", "proud", tag="sweet"),
            cta("abhishek", "Tag karo jo tumse zyada pyaar karta hai!", "टैग करो जो तुमसे ज़्यादा प्यार करता है!",
                "Unhe tag karo", ["hearts"], seated)]


def ep_aux_war(e, seated):
    return [V("Wapas jaate waqt car mein gaana main chalaungi.", "वापस जाते वक़्त कार में गाना मैं चलाऊँगी।", "determined", "surprised",
              card="hook", card_text="Car mein aux kiske paas?"),
            A("Rule hai, Vidhi. Driver gaana chunta hai.", "रूल है, विधि। ड्राइवर गाना चुनता है।", "proud", "pout"),
            V("Tumhari playlist sunke neend aati hai.", "तुम्हारी प्लेलिस्ट सुनके नींद आती है।", "teasing", "pout"),
            A("Wo lo-fi hai. Relaxing hai.", "वो लो-फ़ाई है। रिलैक्सिंग है।", "proud", "teasing", m="shrug"),
            V("Theek hai. Toh aaj main drive karungi.", "ठीक है। तो आज मैं ड्राइव करूँगी।", "teasing", "surprised"),
            A("…Tum hi gaana chala lo.", "…तुम ही गाना चला लो।", "shy", "laugh", tag="punch"),
            V("Dekha, Abhishek? Rule bhi mera.", "देखा, अभिषेक? रूल भी मेरा।", "wink", "shy"),
            A("Bas ek gaana mera?", "बस एक गाना मेरा?", "pout", "teasing", lo=1.6),
            V("Haan. Agle saal.", "हाँ। अगले साल।", "laugh", "pout", tag="punch"),
            cta("abhishek", "Tumhari car mein aux kiske paas rehta hai? Comment karo!", "तुम्हारी कार में ऑक्स किसके पास रहता है? कमेंट करो!",
                "Aux kiske paas?", ["hearts"], seated),
            btn("abhishek", "Waise… car meri hai.", "वैसे… कार मेरी है।", "playful", "pout", o="idle")]


def ep_ziddi(e, seated):
    return [A("Hum dono mein zyada ziddi kaun hai?", "हम दोनों में ज़्यादा ज़िद्दी कौन है?", "teasing", "pout",
              card="question", card_text="Ziddi kaun?"),
            V("Tum.", "तुम।", "determined", "surprised", m="challenge_point", lo=1.5),
            A("Nahi, tum.", "नहीं, तुम।", "determined", "pout", m="challenge_point", lo=1.6),
            V("Tum!", "तुम!", "pout", "determined", tag="punch", lo=1.5),
            A("Theek hai… main.", "ठीक है… मैं।", "shy", "proud", m="shrug", lo=1.8),
            V("Dekha? Main jeet gayi. Kyunki main ziddi hoon.", "देखा? मैं जीत गई। क्योंकि मैं ज़िद्दी हूँ।", "laugh", "laugh",
              o="facepalm", tag="punch"),
            cta("abhishek", "Tumhari jodi mein ziddi kaun? Comment karo!", "तुम्हारी जोड़ी में ज़िद्दी कौन? कमेंट करो!",
                "Ziddi kaun? Comment karo", ["confetti"])]


def ep_shaadi_ke_baad(e, seated):
    return [A("Vidhi, shaadi ke baad sabse pehle kya karenge?", "विधि, शादी के बाद सबसे पहले क्या करेंगे?", "smile", "smile",
              card="hook", card_text="Shaadi ke baad pehla plan?"),
            V("Pehle do din sirf sona.", "पहले दो दिन सिर्फ़ सोना।", "happy", "surprised"),
            A("Bas? Aur romantic plan?", "बस? और रोमैंटिक प्लान?", "pout", "laugh"),
            V("Tumhare haath ki chai. Roz.", "तुम्हारे हाथ की चाय। रोज़।", "love", "surprised", tag="sweet"),
            A("Ye toh lifetime contract ho gaya.", "ये तो लाइफ़टाइम कॉन्ट्रैक्ट हो गया।", "laugh", "wink", tag="punch"),
            V("Haan. Aur tum sign kar chuke ho.", "हाँ। और तुम साइन कर चुके हो।", "wink", "shy", m="point_cam"),
            cta("abhishek", "Shaadi ke baad tumhara pehla plan? Comment karo!", "शादी के बाद तुम्हारा पहला प्लान? कमेंट करो!",
                "Tumhara pehla plan?", ["hearts"], seated)]


# key: (function, title, kind, where, outfit). where = a casual set (restaurant / cinema / boutique) or one of the
# outfit's palace sets (data/sets.json look_sets)
HAND_EPISODES = {
    "aunty_sawaal": (ep_aunty_sawaal, "Shaadi wali aunty ka sawaal", "shaadi", "palace_lawn", "E4"),
    "khana_kab": (ep_khana_kab, "Khana kab khulega?", "shaadi", "palace_lawn", "E2"),
    "same_lehenga": (ep_same_lehenga, "Same lehenga emergency", "shaadi", "varmala_stage", "E4"),
    "uncle_step": (ep_uncle_step, "Har sangeet mein woh uncle", "shaadi", "banquet_hall", "E3"),
    "dulha_late": (ep_dulha_late, "Dulha abhi tak nahi aaya", "shaadi", "palace_gate", "E4"),
    "rishta_gossip": (ep_rishta_gossip, "Shaadi ki asli gossip", "shaadi", "corridor", "E3"),
    "photographer": (ep_photographer, "Shaadi ka photographer", "shaadi", "palace_gate", "E2"),
    "shopping_bags": (ep_shopping_bags, "Ek shaadi, gyarah bags", "shaadi", "boutique", "E4"),
    "sangeet_step": (ep_sangeet_step, "Ek step, full confidence", "shaadi", "banquet_hall", "E3"),
    "dream_shaadi": (ep_dream_shaadi, "Hamari dream shaadi", "dream", "restaurant", "E5"),
    "pehla_message": (ep_pehla_message, "Pehla message kisne kiya?", "bfgf", "restaurant", "E1"),
    "late_reply": (ep_late_reply, "Online the… reply kyun nahi?", "bfgf", "cinema", "E1"),
    "contact_name": (ep_contact_name, "Phone mein mera naam kya hai?", "bfgf", "boutique", "E1"),
    "bite": (ep_bite, "Ek bite doge?", "bfgf", "restaurant", "E1"),
    "photo": (ep_photo, "Boyfriend wali photo", "bfgf", "boutique", "E1"),
    "sorry": (ep_sorry, "Sorry kaun bolta hai?", "bfgf", "cinema", "E1"),
    "movie_night": (ep_movie_night, "Movie night: kaun zyada…?", "bfgf", "cinema", "E1"),
    "trip": (ep_trip, "Pahaad ya beach?", "bfgf", "restaurant", "E1"),
    "pehli_nazar": (ep_pehli_nazar, "Pehli nazar mein…", "bfgf", "restaurant", "E1"),
    "planner": (ep_planner, "Planner vs chill", "bfgf", "boutique", "E1"),
    "rapid_fire": (ep_rapid_fire, "Rapid fire!", "bfgf", "cinema", "E1"),
    "zyada_pyaar": (ep_zyada_pyaar, "Zyada pyaar kaun karta hai?", "bfgf", "restaurant", "E1"),
    "aux_war": (ep_aux_war, "Car mein aux kiske paas?", "bfgf", "restaurant", "E1"),
    "ziddi": (ep_ziddi, "Ziddi kaun?", "bfgf", "palace_courtyard", "E1"),
    "shaadi_ke_baad": (ep_shaadi_ke_baad, "Shaadi ke baad pehla plan", "dream", "cinema", "E1"),
}
# the posting order: a shaadi-gossip reel and a bf/gf reel every day
HAND_ORDER = ["aunty_sawaal", "pehla_message", "khana_kab", "late_reply", "same_lehenga", "bite", "uncle_step", "contact_name",
         "dulha_late", "movie_night", "rishta_gossip", "photo", "photographer", "sorry", "shopping_bags", "aux_war",
         "sangeet_step", "trip", "dream_shaadi", "pehli_nazar", "ziddi", "rapid_fire", "planner", "zyada_pyaar", "shaadi_ke_baad"]


def _library():
    """the written episode library (data/episodes/*.txt, tools/episodes.py) after the 25 hand-made ones; posting order
    alternates a date-life reel and a wedding-gossip reel"""
    import episodes
    eps = episodes.load_all()
    reg = {}
    for ep in eps:
        reg[ep["key"]] = ((lambda e, seated, _ep=ep: episodes.build_raw(_ep, seated)), ep["title"], episodes.kind_of(ep),
                          ep["where"], ep["outfit"])
    def rotate(group):                       # round-robin over the files: mehendi, sangeet, day wedding, dream... in turn
        by_file = {}
        for e in group:
            by_file.setdefault(e["src"].split(":")[0], []).append(e["key"])
        lists, out = list(by_file.values()), []
        for i in range(max(len(x) for x in lists) if lists else 0):
            out += [x[i] for x in lists if i < len(x)]
        return out
    eps = [e for e in eps if episodes.kind_of(e) not in ("valentine", "festival")]   # those post on their own day
    auto = [e["key"] for e in eps if e["key"].startswith("auto_")]                   # tools/writer.py: appended LAST,
    eps = [e for e in eps if not e["key"].startswith("auto_")]                       # so no planned day ever moves
    world = rotate([e for e in eps if e["key"].startswith(WORLD_PREFIX)])            # the wide-world pack: woven in
    eps = [e for e in eps if not e["key"].startswith(WORLD_PREFIX)]                  # from WORLD_FROM (below)
    shaadi = rotate([e for e in eps if episodes.kind_of(e) != "bfgf"])
    bfgf = rotate([e for e in eps if episodes.kind_of(e) == "bfgf"])
    order = []
    for k in range(max(len(shaadi), len(bfgf))):       # after the 25 hand-made ones (odd count): date life first,
        order += bfgf[k:k + 1] + shaadi[k:k + 1]       # so the two kinds keep taking turns
    return reg, order + auto, world


WORLD_PREFIX = "world_"            # data/episodes/n*.txt: sport, travel, home, office, mandir, game night
WORLD_FROM = dt.date(2026, 12, 7)  # they join the posting order from this day: one after every two planned reels
WORLD_EVERY = 2
EPISODES = dict(HAND_EPISODES)
ORDER = list(HAND_ORDER)
_reg, _ord, _world = _library()
EPISODES.update(_reg)
ORDER += _ord
ORDER_INDEX = {k: i for i, k in enumerate(ORDER)}
EXTRA_TAGS = {"shaadi": ["#ShaadiGossip", "#IndianWedding", "#WeddingSeason"], "bfgf": ["#BfGfGoals", "#DateNight"],
              "dream": ["#DreamWedding", "#FutureGoals"], "valentine": ["#ValentinesWeek", "#ValentinesDay", "#CoupleGoals"],
              "festival": ["#FestiveSeason", "#IndianFestivals"]}


# the wide-world places get their own tags (generic only - no league, team, brand or real place)
PLACE_TAGS = {"cricket_ground": ["#Cricket", "#GullyCricket"], "football_ground": ["#Football", "#FootballFever"],
              "stadium_stands": ["#MatchDay", "#CricketFever"], "beach": ["#BeachVibes", "#BeachDay"],
              "cruise_deck": ["#CruiseLife", "#SeaView"], "bus_stop": ["#BusStop", "#DailyLife"],
              "road_trip": ["#RoadTrip", "#BikeRide"], "mountain_trail": ["#Trekking", "#Mountains"],
              "glacier": ["#SnowMountains", "#Glacier"], "kitchen": ["#KitchenComedy", "#GharKaKhana"],
              "bedroom": ["#LazyDay", "#RelatableLife"], "prayer_room": ["#GanpatiBappa", "#Bhakti"],
              "office": ["#OfficeLife", "#OfficeComedy"], "casino_lounge": ["#GameNight", "#ThemeParty"]}


def _festivals():
    """data/festivals.json -> {date: [(slot, key, occasion)...]} and {key: occasion}. Each occasion's episodes take its
    slots (default: the first ones); the regular order fills the rest of that day."""
    occ = load("festivals")["occasions"]
    days, of_key = {}, {}
    for o in occ:
        d = dt.date.fromisoformat(o["date"])
        slots = o.get("slots") or list(range(1, len(o["episodes"]) + 1))
        if len(slots) != len(o["episodes"]):
            raise ValueError("festival %s: %d episodes, %d slots" % (o["id"], len(o["episodes"]), len(slots)))
        for slot, key in zip(slots, o["episodes"]):
            days.setdefault(d, []).append((slot, key, o))
            of_key[key] = o
    for d, lst in days.items():
        used = [x[0] for x in lst]
        if len(set(used)) != len(used):
            raise ValueError("festivals: two episodes in one slot on %s: %s" % (d, sorted(used)))
        lst.sort(key=lambda x: x[0])
    return days, of_key


SPECIAL, OCCASION = _festivals()


def seated_set(name):
    return name in ("restaurant", "cinema", "valentine_cafe")


def direct(raw, first_set):
    """default camera language for a conversation: hook on a medium + crash zoom, then shot-reverse-shot close-ups,
    a side-angle medium when the same person keeps talking, crash zooms on punchlines, soft two-shots on sweet beats"""
    moves = ["push_in", "slow_push", "handheld", "drift", "push_in", "slow_push"]
    out, prev, cur_set, mi = [], None, first_set, 0
    for i, b in enumerate(raw):
        b = dict(b)
        tag = b.pop("tag", None)
        lo = b.pop("lo", 1.8)
        rom, dev = b.pop("rom"), b.pop("dev")
        who = b.get("speaker")
        cur_set = b.get("set") or cur_set
        seated = seated_set(cur_set)
        if i == 0:
            b.setdefault("shot", "two_shot")          # heads sit low enough for the big hook card on top
            if b.get("card") in ("hook", "question") and b["shot"] in ("low_hero", "medium", "close_vidhi", "close_abhishek"):
                b["shot"] = "two_shot"
            b.setdefault("move", "crash_zoom")
            b.setdefault("fx", ["speed_lines"])
            lo = max(lo, 2.6)
        elif tag == "punch":
            b.setdefault("shot", "close_%s" % who)
            b.setdefault("move", "crash_zoom")
            b.setdefault("trans", "whip")
        elif tag == "sweet":
            b.setdefault("shot", "two_shot")
            b.setdefault("move", "slow_push")
            b.setdefault("crowd_focus", "soft")
            b.setdefault("fx", ["hearts"])
            lo = max(lo, 2.6)
        elif tag == "pitch":                          # straight to the viewer: the speaker's close-up, the card below
            b.setdefault("shot", "close_%s" % who)
            b.setdefault("move", "slow_push")
        elif tag == "button":
            b.setdefault("shot", "two_shot")
            b.setdefault("move", "slow_push")
        elif tag in ("cta", "info", "reveal"):
            b.setdefault("shot", "two_shot")
            b.setdefault("move", "pull_out" if tag == "cta" else "drift")
        else:
            if who == prev:
                b.setdefault("shot", "medium")
                b.setdefault("side", 16 if i % 2 else -16)
            else:
                b.setdefault("shot", "close_%s" % who)
            b.setdefault("move", moves[mi % len(moves)])
            mi += 1
        if seated and b.get("shot") in ("low_hero", "high_angle", "wide", "establishing", "fg_frame"):
            b["shot"] = "medium"
        if seated and b.get("duet"):
            raise ValueError("beat %d: no couple dance while seated in %s" % (i + 1, cur_set))
        b["seconds"] = secs(dev, lo)
        if tag == "punch" and b.get("shot") != "insert" and not b.get("duet"):
            b.setdefault("react", True)               # cut to the listener as the punchline lands
        if lo > 1.8 or i == 0 or tag in ("sweet", "reveal") or b.get("duet"):
            b["min_s"] = lo                           # retime keeps this much room (hook card, dance, reveal)
        b["line"], b["caption"], b["_tag"] = dev, rom, tag or ("dance" if b.get("duet") else None)
        prev = who
        out.append(b)
    return out


def finalize(beats, ad=True):
    """the voice-fit window (retime.py cuts the dead air after the voice exists): 25 s minimum incl. the end card
    (no end card on a reel without the ad: a 1 s breath, make_plan.END_TAIL_S)"""
    total = sum(b["seconds"] for b in beats)
    end_s = 1.2 if any(b.get("button") or b.get("card") == "pitch" for b in beats) else 2.5 if ad else 1.0
    lo_total = 25.2 - end_s
    if total > 49.7 - end_s:                         # story <= 45 s + the ~4 s order pitch
        raise ValueError("%.1f s of beats: too long for a 45 s reel - cut a line" % total)
    if total < lo_total:      # give the time to the sweet / reveal / dance / CTA beats, not to the jokes
        need = lo_total - total
        slow = [b for b in beats if b.get("_tag") in ("sweet", "reveal", "dance", "cta", "info")] or beats
        for b in slow:
            add = min(need / len(slow), 6.5 - b["seconds"])
            b["seconds"] = round(b["seconds"] + max(0.0, add), 1)
        total = sum(b["seconds"] for b in beats)
        for b in beats:                                             # still short: spread the rest over every beat
            if total >= lo_total:
                break
            add = min(lo_total - total, 0.6, 6.5 - b["seconds"])
            b["seconds"] = round(b["seconds"] + max(0.0, add) + 0.04, 1)
            total = sum(x["seconds"] for x in beats)
    return beats


def expr_fill(beats, rnd):
    for b in beats:
        b.setdefault("expr", {"vidhi": rnd.choice(["happy", "smile", "excited"]), "abhishek": rnd.choice(["happy", "smile", "proud"])})


def script(series, e, day, k, title, beats, look=None, end_fx=None, seated_end=False):
    order = ["line", "caption", "speaker", "shot", "seconds", "expr", "motion", "duet", "card", "card_text", "set", "insert",
             "move", "trans", "side", "fx", "slowmo", "crowd_focus", "react", "button", "min_s", "hold", "give"]
    bl = [{key: b[key] for key in order if b.get(key) is not None} for b in beats]
    s = {"outfit": e, "lang": "hi", "screen_script": "roman", "series": series, "post_date": day.isoformat(),
         "video_id": "%s-%s-%s" % (day.isoformat(), series, e), "title": title, "beats": bl,
         "crowd": {"count": 12, "focus": "natural"}, "end_fx": end_fx or ["hearts"],
         "end_motion": ({"vidhi": "sway", "abhishek": "couple_sway"} if seated_end else
                        {"vidhi": "duet_heart@vidhi", "abhishek": "duet_heart@abhishek"})}
    if look:
        s["look"] = look
    return s


SACRED_SETS = ("prayer_room",)       # the home mandir with Ganpati ji's murti
LOUD_MOVES = ("laugh_bounce", "victory_jump", "cheer_jump", "fist_pump", "thumka", "fan_cheer", "shoulder_shimmy",
              "hop_back", "challenge_point", "retro_twist", "bhangra_shoulders", "baraat_dance", "twirl")


def devotional(s):
    """in front of the murti the reel turns gentle: no hearts, no hug duet, no bouncing laugh, no speed lines or whip
    cuts - folded hands, a soft push, a few sparkles, the devotional music and no comic stings (sfx.py)"""
    cur, any_ = None, False
    for b in s["beats"]:
        cur = b.get("set") or cur
        if cur not in SACRED_SETS:
            continue
        any_ = True
        fx = [("sparkle_burst" if f == "hearts" else f) for f in (b.get("fx") or []) if f != "speed_lines"]
        if fx:
            b["fx"] = list(dict.fromkeys(fx))
        else:
            b.pop("fx", None)
        if b.get("move") == "crash_zoom":
            b["move"] = "slow_push"
        if b.get("trans") == "whip":
            b.pop("trans")
        if b.get("duet"):
            b.pop("duet")
            b["motion"] = {"vidhi": "namaste", "abhishek": "namaste"}
        mo = b.get("motion") or {}
        folded = any(m in ("namaste", "pray", "aarti") for m in mo.values())
        for who, m in list(mo.items()):
            if m in LOUD_MOVES:
                mo[who] = "namaste" if folded else "idle"
    if any_:
        s["end_motion"] = {"vidhi": "namaste", "abhishek": "namaste"}
        s["end_fx"] = ["sparkle_burst"]
        s.setdefault("music_mood", "devotional")
    return s


# owner, 15 Dec 2026: "don't just use Abhishek and Vidhi - keep using random names in every video". The two characters
# keep their faces, voices and looks; every reel from 15 Dec calls them by a new pair of (fictional, common) names, in
# the dialogue, the voice, the subtitles, the title, the caption and the cover. "abhishek" / "vidhi" stay as the
# characters' ids inside the code (speaker, rig, voice). No deity names, no famous real or film couples, nobody the
# page tags (Jinesh, Dikshit). Two lists of different lengths: the pairs keep changing; a name comes back after ~a week.
NAMES_FROM = dt.date(2026, 12, 15)
HIS_NAMES = [("Rahul", "राहुल"), ("Karan", "करण"), ("Rohan", "रोहन"), ("Aman", "अमन"), ("Arjun", "अर्जुन"), ("Kabir", "कबीर"),
             ("Nikhil", "निखिल"), ("Varun", "वरुण"), ("Yash", "यश"), ("Aditya", "आदित्य"), ("Kunal", "कुणाल"),
             ("Ankit", "अंकित"), ("Vivek", "विवेक"), ("Harsh", "हर्ष"), ("Mayank", "मयंक"), ("Gaurav", "गौरव"), ("Sahil", "साहिल"),
             ("Ishaan", "ईशान"), ("Dev", "देव"), ("Akash", "आकाश"), ("Tushar", "तुषार"), ("Pranav", "प्रणव"), ("Manav", "मानव"),
             ("Rishabh", "ऋषभ"), ("Kartik", "कार्तिक"), ("Neel", "नील"), ("Sameer", "समीर"), ("Ayush", "आयुष"), ("Chirag", "चिराग"),
             ("Vikas", "विकास")]
HER_NAMES = [("Priya", "प्रिया"), ("Sneha", "स्नेहा"), ("Neha", "नेहा"), ("Riya", "रिया"), ("Pooja", "पूजा"), ("Kavya", "काव्या"),
             ("Isha", "ईशा"), ("Tanvi", "तन्वी"), ("Meera", "मीरा"), ("Ananya", "अनन्या"), ("Nisha", "निशा"), ("Aditi", "अदिति"),
             ("Shruti", "श्रुति"), ("Pallavi", "पल्लवी"), ("Komal", "कोमल"), ("Megha", "मेघा"), ("Diya", "दिया"), ("Sakshi", "साक्षी"),
             ("Muskan", "मुस्कान"), ("Tanya", "तान्या"), ("Kriti", "कृति"), ("Payal", "पायल"), ("Sonal", "सोनल"), ("Ritika", "रितिका"),
             ("Aarohi", "आरोही"), ("Khushi", "ख़ुशी"), ("Naina", "नैना"), ("Simran", "सिमरन"), ("Anjali", "अंजलि")]
NO_PAIRS = {("Rahul", "Anjali"), ("Kabir", "Naina"), ("Aditya", "Naina"), ("Rahul", "Simran"), ("Karan", "Simran"),
            ("Arjun", "Simran"), ("Dev", "Simran")}       # film couples people would recognise
_HIS_ORDER = random.Random("his-names").sample(range(len(HIS_NAMES)), len(HIS_NAMES))
_HER_ORDER = random.Random("her-names").sample(range(len(HER_NAMES)), len(HER_NAMES))
_DEV_WORD = r"(?<![\u0900-\u0963\u0966-\u097F])%s(?![\u0900-\u0963\u0966-\u097F])"   # the danda (।) ends a word


def names_for(day, k, avoid=()):
    """(his (Roman, Devanagari), hers) for reel k of `day`; None before NAMES_FROM (the Abhishek & Vidhi days).
    `avoid` = names the episode already uses for somebody else ("Uska naam toh Pooja hai")."""
    if day < NAMES_FROM:
        return None
    n = (day - NAMES_FROM).days * 7 + k - 1          # 7 per day: festival nights never repeat a name
    i, j = n, n * 3 + n // len(HER_NAMES)
    while HIS_NAMES[_HIS_ORDER[i % len(HIS_NAMES)]][0] in avoid:
        i += 7
    while True:
        him, her = HIS_NAMES[_HIS_ORDER[i % len(HIS_NAMES)]], HER_NAMES[_HER_ORDER[j % len(HER_NAMES)]]
        if (him[0], her[0]) not in NO_PAIRS and her[0] not in avoid:
            return him, her
        j += 7


def rename(s, him, her):
    """the reel's own names for the two of them: every Abhishek / अभिषेक -> him, Vidhi / विधि -> her (whole words)"""
    subs = [(re.compile(r"\bAbhishek\b"), him[0]), (re.compile(r"\bVidhi\b"), her[0]),
            (re.compile(_DEV_WORD % "अभिषेक"), him[1]), (re.compile(_DEV_WORD % "विधि"), her[1])]

    def fix(t):
        for rx, new in subs:
            t = rx.sub(new, t)
        return t
    s["title"] = fix(s["title"])
    for b in s["beats"]:
        for key in ("line", "caption", "card_text"):
            if b.get(key):
                b[key] = fix(b[key])
    s["names"] = {"abhishek": list(him), "vidhi": list(her)}
    return s


CASUAL_LOOKS = ("C1", "C2", "C3", "C4", "C5", "C6", "C7")      # owner, 12 Dec 2026: "add new outfits"
NEW_LOOKS_FROM = dt.date(2026, 12, 14)                            # 12-13 Dec were already rendered with C1 / C2


def build(key, day, k=1):
    """one episode -> one script (Hindi/Hinglish)"""
    fn, title, kind, where, outfit = EPISODES[key]
    look = None
    casual = load("sets")["casual_sets"]
    if outfit in load("sets")["looks"]:              # the episode names its casual look (V1 / V2 for Valentine's Week)
        look, outfit = outfit, "E1"
    cyc = cycle_of(key, day)                         # a rerun is remixed: other place, other look (writer.py)
    where = relocated(key, fn, outfit, where, cyc)
    first = ev_set(outfit, day.toordinal() + k + cyc) if where == "palace" else where
    if first in casual and look is None:
        pool = CASUAL_LOOKS if day >= NEW_LOOKS_FROM else CASUAL_LOOKS[:2]
        look = pool[(day.toordinal() + k + cyc) % len(pool)]
    raw = fn(outfit, seated_set(first))
    raw[0].setdefault("set", first)
    occ = OCCASION.get(key)
    if not (occ and occ.get("music") == "reflective"):
        auto_props(raw, first)
    quiet = bool(occ and occ.get("music") == "reflective")
    last_set = first
    for b in raw:
        last_set = b.get("set") or last_set
    sacred = last_set in SACRED_SETS
    ad = has_ad(day, k)
    if ad:
        raw.append(pitch("%s-%s-%d" % (day.isoformat(), key, k), gentle=quiet or sacred))
    beats = finalize(direct(raw, first), ad)
    last = first
    for b in beats:
        last = b.get("set") or last
    expr_fill(beats, random.Random("ep-%s-%s" % (key, day)))
    s = script(key, outfit, day, k, title, beats, look=look, end_fx=next((r.get("fx") for r in raw if r.get("card") == "cta"), raw[-1].get("fx")), seated_end=seated_set(last))
    s["series"] = "%s:%s" % (kind, key)
    s["ad"] = ad                                       # the order pitch + DM card at the end (1 reel in 4)
    said = set(re.findall(r"[A-Z][a-z]+", " ".join([s["title"]] + [b.get(x, "") for b in s["beats"] for x in ("caption", "card_text")])))
    nm = names_for(day, k, avoid=said)
    if nm:
        rename(s, *nm)                                 # a new pair of names in every reel (from 15 Dec 2026)
    if occ and occ.get("music"):                       # a festival day's own music mood (patriotic, reflective...)
        s["music_mood"] = occ["music"]
    return devotional(s)


def cycle_of(key, day):
    """0 the first time an episode posts, 1 on its first rerun (the order wrapped round), 2 ..."""
    if key not in ORDER_INDEX or day < START:
        return 0
    i0, n = max(0, day_start(day)), max(1, len(ORDER))
    for r in range(regular_used(day)):
        if ORDER[(i0 + r) % n] == key:
            return (i0 + r) // n
    return i0 // n


def relocated(key, fn, outfit, where, cycle=0):
    """data/sets.json "relocate": a restaurant episode that never mentions the restaurant moves to the chai tapri or
    the park (the same one every time, from the key; a rerun takes the other one)"""
    rl = load("sets").get("relocate") or {}
    if where != rl.get("from"):
        return where
    text = " ".join(b.get("rom", "") for b in fn(outfit, True)).lower()
    if any(re.search(r"\b%s" % w, text) for w in rl.get("unless", [])):
        return where
    return rl["to"][(int(hashlib.md5(key.encode()).hexdigest(), 16) + cycle) % len(rl["to"])]


def auto_props(raw, first_set):
    """the prop director (data/props.json "auto"): an episode with no props of its own gets ONE - the first line that
    names something (chai, popcorn, samose, the bill, mehendi, kulfi...) in a set where it belongs: the speaker holds
    it from that line until the scene changes or they dance. In place, on the raw beats."""
    if any(b.get("hold") or b.get("give") for b in raw):
        return None
    cfg = load("props")
    auto, props = cfg.get("auto") or {}, cfg["props"]
    words = auto.get("words", {})
    cur = first_set
    for i, b in enumerate(raw):
        cur = b.get("set") or cur
        who = b.get("speaker")
        if who not in ("vidhi", "abhishek") or b.get("duet"):
            continue
        text = " " + re.sub(r"[^a-z ]", " ", b.get("rom", "").lower()) + " "
        hit = next((pr for w, pr in words.items() if " %s " % w in text and pr in props), None)
        if not hit:
            continue
        where = auto.get("sets", {}).get(hit, ["*"])
        if "*" not in where and not any(cur == s_ or cur.startswith(s_) for s_ in where):
            continue
        b["hold"] = {who: hit}
        scene = cur
        for b2 in raw[i + 1:]:
            if (b2.get("set") and b2["set"] != scene) or b2.get("duet"):
                b2["hold"] = dict(b2.get("hold") or {}, **{who: None})
                break
        return hit
    return None


def regular_on(day):
    """reels a day from the regular posting order (PER_DAY)"""
    n = PER_DAY[0][1]
    for d0, k in PER_DAY:
        if day >= d0:
            n = k
    return n


def reels_on(day):
    """how many reels go out that day: the regular rate, or more if a festival day lists more episodes than that"""
    return max(regular_on(day), len(SPECIAL.get(day, [])))


def fest_slots(day):
    """{slot: festival episode} for the day. The festival plans were written for 7 slots a day; a shorter day keeps
    their order and spread (first / middle / last of the night) squeezed into its own slots"""
    sp = sorted(SPECIAL.get(day, []))
    n = reels_on(day)
    if not sp:
        return {}
    if n >= 7 and max(s for s, _, _ in sp) <= n:
        return {s: k for s, k, _ in sp}
    slots, prev = [], 0
    for s, _, _ in sp:
        x = max(prev + 1, 1 + int(round((s - 1) * (n - 1) / 6.0)))
        slots.append(x)
        prev = x
    for i in range(len(slots) - 1, -1, -1):                  # never past the day's last slot
        slots[i] = min(slots[i], n - (len(slots) - 1 - i))
    return {x: k for x, (_, k, _) in zip(slots, sp)}


def regular_used(day):
    """how many reels of the regular order that day takes (the festival episodes take the other slots)"""
    return max(0, reels_on(day) - len(SPECIAL.get(day, [])))


def day_start(day):
    """index in ORDER of the day's first regular reel: every regular reel of the days before. Festival days (Valentine's
    Week, Christmas, Holi...) take some slots - the order carries on after them, nothing skipped or repeated"""
    if day < START:
        return (day - START).days * PER_DAY[0][1]
    i = 0
    for j, (d0, k) in enumerate(PER_DAY):
        d1 = min(PER_DAY[j + 1][0] if j + 1 < len(PER_DAY) else day, day)
        if d1 > d0:
            i += (d1 - d0).days * k - sum(k - regular_used(d) for d in SPECIAL if d0 <= d < d1)
    return i + sum(n for d, n in EARLY.items() if d < day)


def early_keys(day):
    """the order's episodes posted early on that day (EARLY), after its own plan"""
    i = day_start(day) + regular_used(day)
    return [ORDER[(i + n) % len(ORDER)] for n in range(EARLY.get(day, 0))]


def plan_day(day, per_day=None):
    """the day's reels in posting order: festival episodes in their slots, the regular order in the rest
    (per_day: that many from the regular order only - tests / by hand)"""
    i = day_start(day)
    if per_day:
        return [ORDER[(i + n) % len(ORDER)] for n in range(per_day)]
    fest = fest_slots(day)
    out, r = [], 0
    for slot in range(1, reels_on(day) + 1):
        if slot in fest:
            out.append(fest[slot])
        else:
            out.append(ORDER[(i + r) % len(ORDER)])
            r += 1
    return out


def _weave(order, new, cut, every=WORLD_EVERY):
    """the order up to `cut` stays exactly as it was (days already planned / posted keep their reels); after it, one new
    episode after every `every` planned ones - the new places arrive steadily, nothing planned is skipped"""
    out, j = list(order[:cut]), 0
    for i, key in enumerate(order[cut:]):
        out.append(key)
        if (i + 1) % every == 0 and j < len(new):
            out.append(new[j])
            j += 1
    return out + list(new[j:])


ORDER = _weave(ORDER, _world, max(0, day_start(WORLD_FROM)))
ORDER_INDEX = {k: i for i, k in enumerate(ORDER)}


def pick_tags(brand, *topical, seed=0):
    """exactly brand["hashtag_max"] (5) hashtags a post. The first slots (2; 3 on a festival) go to the reel's topic: the
    festival's tags first, then the series / place tags taking turns, then the page's general ones if the topic has too few.
    The rest are VIRAL reach tags (brand["hashtags_viral"], the most used Reels tags): a different run of the list for every
    reel (seed), so the day's seven posts do not all carry the same tags. hashtags_core (empty: owner cancelled the fixed page
    tags on 7 Dec 2026) would always stay if the owner lists any."""
    top, core = brand["hashtag_max"], brand["hashtags_core"]
    occ, rest = topical[0], [t for pair in itertools.zip_longest(*topical[1:]) for t in pair if t]
    slots = top - len(core)
    pool = [t for t in dict.fromkeys(occ + rest + brand["hashtags"]) if t not in core]
    topic = pool[:min(slots, brand["hashtag_topical_festival"] if occ else brand["hashtag_topical"])]
    viral, v = [], brand["hashtags_viral"]
    for k in range(len(v)):
        t = v[(seed + k) % len(v)]
        if t not in topic and t not in core:
            viral.append(t)
    out = topic + viral[:slots - len(topic)]
    out += [t for t in pool if t not in out][:slots - len(out)]
    return out + core


SHARE_LINES = ["Apne partner ko bhejo 😂", "Tag karo apni jodi ko 👀", "Partner ko send karo, reaction batana 😏",
               "Uss dost ko bhejo jo bilkul aisa hai 😂", "Tag karo jisko ye dikhana zaroori hai 👀", "Send karo, dekhte hain kya bolte hain 😌"]
CLOSE_LINES = ["Aisi video aapke naam se? DM \"ORDER\" {page} 💌", "Roz naya scene. Follow {page} 🎬",
               "Apni shaadi ki aisi video? DM \"ORDER\" {page} 💌", "Follow {page} for daily couple scenes 🎬"]
FOLLOW_LINES = ["Roz naya scene. Follow {page} 🎬", "Follow {page} for daily couple scenes 🎬",
                "Har raat naya scene. Follow {page} 🌙", "Agli nok-jhok kal raat. Follow {page} 💛"]


def _short(t, n=58):
    """a dialogue line for the caption: its first sentence when the whole line is long"""
    t = t.strip()
    if len(t) <= n:
        return t
    m = re.match(r"(.+?[.?!])\s", t + " ")
    return m.group(1) if m and len(m.group(1)) <= n + 12 else t[:n].rsplit(" ", 1)[0] + "..."


def _question(t):
    """the reel's own question to the viewer, without 'Comment karo'"""
    t = re.sub(r"\s*Comment karo[,!.]*\s*$", "", t.strip(), flags=re.I)
    t = re.sub(r"^Comment karo,?\s*", "", t, flags=re.I).strip()
    return (t[:1].upper() + t[1:]) if t else ""


def post_caption(s):
    """the Instagram caption (owner, 11 Dec 2026: "captions are so dead"). Crisp and different on every reel:
      Him: "<his line>"            <- the reel's own opening exchange: the first two lines read in the feed preview
      Her: "<her line>" <emoji>
      <the reel's question> 👇     <- one easy question to answer in the comments
      <a share / tag line>          <- sends and tags are what push a reel to new people (rotates)
      <order or follow line>        <- rotates; the order line only on a reel with the ad (s["ad"], 1 in 4)
      <5 hashtags>
    Festival reels open with the day's greeting."""
    brand = load("brand")
    kind = s["series"].split(":")[0]
    b0 = s["beats"][0]
    last = next((b.get("caption", "") for b in s["beats"] if b.get("card") == "cta"), s["beats"][-1].get("caption", ""))
    occ = OCCASION.get(s["series"].split(":", 1)[1]) if ":" in s["series"] else None
    seed = int(hashlib.md5(("%s %s" % (s.get("post_date", ""), s["title"])).encode()).hexdigest(), 16)
    tags = pick_tags(brand, occ["tags"] if occ else [], EXTRA_TAGS.get(kind, []),
                     PLACE_TAGS.get((b0.get("set") or "").split("/")[0], []), seed=seed)
    emo = {"shaadi": "💍😂", "bfgf": "😂", "dream": "✨", "valentine": "❤️😂", "festival": "✨"}.get(kind, "😂")
    if occ and occ["id"] == "good_friday":                               # a quiet day: no laugh emoji
        emo = "🙏"
    talk = [b for b in s["beats"] if b.get("speaker") in ("abhishek", "vidhi") and b.get("caption") and b.get("card") != "cta"
            and not b.get("pitch")]
    scene = []
    for b in talk[:2]:
        who = "Him" if b["speaker"] == "abhishek" else "Her"
        scene.append('%s: "%s"' % (who, _short(b["caption"])))
    if len(scene) == 2 and talk[0]["speaker"] != talk[1]["speaker"]:
        head = "%s\n%s %s" % (scene[0], scene[1], emo)
    else:                                                                # a monologue / narrated reel: its title
        head = "%s %s" % (b0.get("card_text") or s["title"], emo)
    if occ:
        head = "%s %s%s\n\n%s" % (occ["greeting"], occ["icon"], " " + occ["mention"] if occ.get("mention") else "", head)
    q = _question(last)
    share = SHARE_LINES[seed % len(SHARE_LINES)]
    if "tag karo" in q.lower():                                         # the question already asks for a tag: ask for a send
        share = [x for x in SHARE_LINES if "tag" not in x.lower()][seed % 4]
    lines = {True: [x for x in CLOSE_LINES if "ORDER" in x], False: FOLLOW_LINES}.get(s.get("ad"), CLOSE_LINES)
    #        the ad reel's caption carries the order line, the other 3 a follow line (no "ad" key: before 15 Dec)
    close = lines[(seed // 7) % len(lines)].format(page=brand["page"])
    body = "%s 👇\n%s" % (q, share) if q else share
    return "%s\n\n%s\n\n%s\n\n%s" % (head, body, close, " ".join(tags))


def write_script_book(root):
    """content/SCRIPTS.md: every reel's dialogue in Roman Hinglish, to read and edit in one place"""
    import glob
    who = {"vidhi": "Vidhi", "abhishek": "Abhishek", "narrator": "VO"}
    with open(os.path.join(root, "SCRIPTS.md"), "w", encoding="utf-8") as f:
        f.write("# Every reel's dialogue (what the subtitles show; the voice says the same in Hinglish)\n")
        for path in sorted(glob.glob(os.path.join(root, "*", "*.hi.script.json"))):
            s = json.load(open(path, encoding="utf-8"))
            f.write("\n## %s %s - %s\n" % (s["post_date"], os.path.basename(path)[:-15], s["title"]))
            for b in s["beats"]:
                card = " _[%s: %s]_" % (b["card"], b.get("card_text", "")) if b.get("card") in ("hook", "question", "cta", "reveal") else ""
                f.write("- **%s:** %s%s\n" % (who.get(b.get("speaker"), "VO"), b.get("caption", ""), card))


def write_library_book(root):
    """content/LIBRARY.md: all episodes in posting order (Roman Hinglish), with the date each one goes out"""
    who = {"V": "Vidhi", "A": "Abhishek"}
    import episodes
    by_key = {e["key"]: e for e in episodes.load_all()}
    days, d = [], START                              # the posting day of each regular episode
    while len(days) < len(ORDER):
        days += [d] * (regular_used(d) + EARLY.get(d, 0))
        d += dt.timedelta(days=1)
    d0, n = PER_DAY[-1]
    with open(os.path.join(root, "LIBRARY.md"), "w", encoding="utf-8") as f:
        f.write("# Episode library - %d episodes, posting order (%d a day from %s; posted %s India time)\n\n" % (
            len(ORDER), n, d0.isoformat(), POST_TIMES))
        f.write("Edit an episode in .claude/skills/couple-reels/data/episodes/*.txt (Roman Hinglish; the voice gets Devanagari "
                "from data/hinglish.txt). The first 25 are in tools/content.py.\n")
        if SPECIAL:
            f.write("\n# Festivals and special days (%s - %s; data/festivals.json - the regular order fills the other "
                    "slots and goes on after)\n" % (min(SPECIAL).isoformat(), max(SPECIAL).isoformat()))
            for d in sorted(SPECIAL):
                names = list(dict.fromkeys("%s %s" % (o["name"], o["icon"]) for _, _, o in SPECIAL[d]))
                f.write("\n### %s - %s\n" % (d.isoformat(), " + ".join(names)))
                for slot, key, o in SPECIAL[d]:
                    fn, title, kind, where, outfit = EPISODES[key]
                    f.write("\n#### slot %d. %s (%s, %s)\n" % (slot, title, where, outfit))
                    for L in by_key[key]["lines"]:
                        tg = L["tags"]
                        mark = " _[%s]_" % L["card"] if L["card"] else ""
                        f.write("- **%s:** %s%s\n" % (who.get(tg[0], tg[0]), L["text"], mark))
            f.write("\n# The regular order\n")
        for i, key in enumerate(ORDER):
            day = days[i]
            fn, title, kind, where, outfit = EPISODES[key]
            f.write("\n## %d. %s - %s (%s, %s %s)\n" % (i + 1, day.isoformat(), title, kind, where, outfit))
            ep = by_key.get(key)
            if ep:
                for L in ep["lines"]:
                    tg = L["tags"]
                    mark = " _[%s]_" % L["card"] if L["card"] else ""
                    f.write("- **%s:** %s%s\n" % (who.get(tg[0], tg[0]), L["text"], mark))
            else:                                       # the 25 hand-made ones
                for b in fn(outfit, False):
                    mark = " _[%s]_" % b["card_text"] if b.get("card_text") else ""
                    f.write("- **%s:** %s%s\n" % (b["speaker"].title(), b["rom"], mark))


def main(argv):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd")
    c = sub.add_parser("calendar")
    c.add_argument("start")
    c.add_argument("end")
    c.add_argument("--per-day", type=int, default=0, help="reels a day (default: PER_DAY in this file)")
    c.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "content"))
    c.add_argument("--no-docs", action="store_true", help="only the day folders (GitHub Actions makes a missing day on the fly)")
    c.add_argument("--docs-days", type=int, default=0, help="CALENDAR.md / SCRIPTS.md cover this many days from start (default: the range)")
    k = sub.add_parser("captions", help="rewrite content/<date>/captions.json from the scripts already there (scripts untouched)")
    k.add_argument("start")
    k.add_argument("end")
    k.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "content"))
    o = sub.add_parser("one")
    o.add_argument("episode")
    o.add_argument("date")
    sub.add_parser("list")
    a = ap.parse_args(argv)
    if a.cmd == "list":
        for k in ORDER:
            fn, title, kind, where, outfit = EPISODES[k]
            print("%-16s %-7s %-10s %s  %s" % (k, kind, where, outfit, title))
        return 0
    if a.cmd == "captions":
        d, d1, n = dt.date.fromisoformat(a.start), dt.date.fromisoformat(a.end), 0
        while d <= d1:
            folder = os.path.join(os.path.abspath(a.out), d.isoformat())
            if os.path.isdir(folder):
                caps = {}
                for name in sorted(x[:-15] for x in os.listdir(folder) if x.endswith(".hi.script.json")):
                    caps[name] = post_caption(json.load(open(os.path.join(folder, name + ".hi.script.json"), encoding="utf-8")))
                write_json(os.path.join(folder, "captions.json"), caps)
                n += len(caps)
            d += dt.timedelta(days=1)
        print("captions: %d rewritten" % n)
        return 0
    if a.cmd == "one":
        print(json.dumps(build(a.episode, dt.date.fromisoformat(a.date)), ensure_ascii=False, indent=2))
        return 0
    out = os.path.abspath(a.out)
    d, d1, rows = dt.date.fromisoformat(a.start), dt.date.fromisoformat(a.end), []
    while d <= d1:
        caps = {}
        for k, key in enumerate(plan_day(d, a.per_day), 1):
            s = build(key, d, k)
            name = "%02d_%s_%s" % (k, key, s["outfit"])
            write_json(os.path.join(out, d.isoformat(), name + ".hi.script.json"), s)
            caps[name] = post_caption(s)
            rows.append((d.isoformat(), k, s["series"], s["title"], s["beats"][0].get("card_text", "")))
        write_json(os.path.join(out, d.isoformat(), "captions.json"), caps)
        d += dt.timedelta(days=1)
    if a.no_docs:
        print("calendar: %d reels -> %s" % (len(rows), out))
        return 0
    if a.docs_days:                                   # the docs look further ahead than the folders
        rows, d = [], dt.date.fromisoformat(a.start)
        for _ in range(a.docs_days):
            for k, key in enumerate(plan_day(d, a.per_day), 1):
                s = build(key, d, k)
                rows.append((d.isoformat(), k, s["series"], s["title"], s["beats"][0].get("card_text", "")))
            d += dt.timedelta(days=1)
    with open(os.path.join(out, "CALENDAR.md"), "w", encoding="utf-8") as f:
        f.write("# Posting calendar - %d reels for %s (Hinglish)\n\n" % (len(rows), load("brand")["page"]))
        f.write("Rendered by .github/workflows/daily.yml the day before from 14:05 India time, posted by post.yml (%s India time, the next reel not "
                "posted yet each time). Captions to paste: content/<date>/captions.json. Dialogue of every reel: "
                "SCRIPTS.md.\n\n" % POST_TIMES)
        f.write("| date | # | episode | title | hook |\n|---|---|---|---|---|\n")
        for r in rows:
            f.write("| %s | %d | %s | %s | %s |\n" % r)
    write_script_book(out)
    write_library_book(out)
    print("calendar: %d reels -> %s" % (len(rows), out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
