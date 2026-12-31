# 逐句秒數：2026-12-21 以 10fps 偵測黃色標記出現時間，再提前 0.4 秒（標記淡入＋起手）；舊值為標記前 1.0 秒，第5單元舊值更錯位跳句
#!/usr/bin/env python3
# Generates Book9 GitHub static pages. Content from user-uploaded textbook PDFs.
import json, os, base64
OUT=os.path.dirname(os.path.abspath(__file__))

PASTEL_CSS = """
/* ===== 2026-12-26 總入口截圖色票（第7-10冊28頁）：一課一色系 =====
   每課只用一個色系（薄荷/天藍/薰衣草/奶油/蜜桃，依單元輪替）的深淺漸層，
   不再逐詞逐卡彩虹輪色；文字深藍/石板灰、圖示跟本課色系、不用粉紅點綴；選中底線、
   關閉鈕、焦點框用本課色系，完成章與站選中底線用該站色系。對話說話者＝同色系深淺五階。
   綜合任務每站用該單元色系（--sc），站內同色。版面/等高規則不變。 */
:root{--navy:#333876;--slate:#55657c;--icon:color-mix(in srgb,var(--accent,#7c5cbf) 76%,#333876);--accentline:var(--accent,#7c5cbf);--accentsoft2:color-mix(in srgb,var(--accent,#7c5cbf) 16%,#fff);--gink:#333876;
--u1:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 10%,#fff) 55%,color-mix(in srgb,var(--accent,#7c5cbf) 18%,#fff));
--u2:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 18%,#fff) 55%,color-mix(in srgb,var(--accent,#7c5cbf) 30%,#fff));
--u3:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 28%,#fff) 55%,color-mix(in srgb,var(--accent,#7c5cbf) 44%,#fff));
--ub:color-mix(in srgb,var(--accent,#7c5cbf) 45%,#fff);
--ub2:color-mix(in srgb,var(--accent,#7c5cbf) 62%,#fff)}
/* 圖示/衍生色一律跟目前課/站色系重算：body 層定義，綜合任務切站改 --accent 即整頁跟色，不再固定薰衣草紫撞薄荷綠（反之亦然） */
body{--icon:color-mix(in srgb,var(--accent,#7c5cbf) 76%,#333876);--accentline:var(--accent,#7c5cbf);--accentsoft2:color-mix(in srgb,var(--accent,#7c5cbf) 16%,#fff);--u1:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 10%,#fff) 55%,color-mix(in srgb,var(--accent,#7c5cbf) 18%,#fff));--u2:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 18%,#fff) 55%,color-mix(in srgb,var(--accent,#7c5cbf) 30%,#fff));--u3:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 28%,#fff) 55%,color-mix(in srgb,var(--accent,#7c5cbf) 44%,#fff));--ub:color-mix(in srgb,var(--accent,#7c5cbf) 45%,#fff);--ub2:color-mix(in srgb,var(--accent,#7c5cbf) 62%,#fff)}
body.mission,body:has(>main.mwrap){--ac:var(--accent);--c2:color-mix(in srgb,var(--accent) 38%,#fff);--line:color-mix(in srgb,var(--accent) 45%,#fff);--border:color-mix(in srgb,var(--accent) 45%,#fff);--lav:var(--c2);--lavsoft:var(--c1);--mint:var(--accent);--mintsoft:var(--c1);--butter:var(--c2);--buttersoft:var(--c1);--accentmid:var(--c2);--accentsoft:var(--c1)}
body{background:linear-gradient(160deg,color-mix(in srgb,var(--accent,#7c5cbf) 11%,#fff),#ffffff 55%,color-mix(in srgb,var(--accent,#7c5cbf) 17%,#fff))!important;color:var(--slate)!important}
h1,h2,h3,.sec-head h2{color:var(--navy)!important}
.small,footer,.sec-desc,.dlgpop-hint{color:#6b7a90!important}
footer a{color:var(--icon)!important}
::selection{background:var(--accentsoft2)}
body>a[href*="portal.html"]{background:var(--u1)!important;border:1px solid var(--ub)!important;color:var(--navy)!important;box-shadow:inset 3px 0 0 var(--accentline),0 3px 10px rgba(85,101,124,.10)!important}
a:focus-visible,button:focus-visible,.imgbtn:focus-visible,input:focus-visible,select:focus-visible,textarea:focus-visible{outline:2px solid var(--accentline)!important;outline-offset:2px}
/* hero 與資訊膠囊：同色系 */
.hero-card{background:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 8%,#fff) 55%,color-mix(in srgb,var(--accent,#7c5cbf) 16%,#fff))!important;border-color:var(--ub)!important}
.hero-tag,.mhero .kicker,.badge,.room-badge,.sec-head .en,#pop .badge2,#sentPop .badge2,#vidPop .badge2,#slotPop .badge2,#slotPop .actpop-kicker,.ordmeta .score,#qTitle,.score,.deck-meta .count,.cat-box .from,.cat-box h3 .from{display:inline-flex!important;align-items:center;justify-content:center;min-height:28px;background:var(--u2)!important;border:1px solid var(--ub)!important;color:var(--navy)!important}
.room-badge{min-height:26px}
.hero-meta{display:flex;flex-wrap:wrap;gap:8px;align-items:stretch}
.hero-meta span{display:inline-flex;align-items:center;justify-content:center;text-align:center;flex:1 1 auto;min-height:34px;padding:5px 14px;line-height:1.35;font-weight:700;background:var(--u2)!important;border:1px solid var(--ub)!important;color:var(--navy)!important}
@media(max-width:640px){.hero-meta{display:grid;grid-template-columns:1fr 1fr}.hero-meta span{min-height:36px;padding:5px 6px}.hero-meta span:last-child{grid-column:1/-1}}
.portal-back,.mwrap .portal-back,body.mission .portal-back{background:var(--u2)!important;border:1px solid var(--ub2)!important;color:var(--navy)!important;box-shadow:inset 3px 0 0 var(--accentline),0 3px 10px rgba(85,101,124,.10)!important}
.mhero h1{background:linear-gradient(92deg,var(--navy),var(--accent,#7c5cbf))!important;-webkit-background-clip:text!important;background-clip:text!important;color:transparent!important}
.mhero .sub{color:var(--slate)!important}
/* 分頁與導覽 */
nav,nav.mnav,nav.pill,body.mission nav.pill{background:linear-gradient(135deg,rgba(255,255,255,.95),color-mix(in srgb,var(--accent,#7c5cbf) 8%,#fff))!important}
nav a,nav button.proj-btn,body.mission nav.pill a,.room-pick a{background:var(--u1)!important;border-color:var(--ub)!important;color:var(--navy)!important}
nav a.home,nav.mnav a.home,body.mission nav.pill a.home{background:var(--u2)!important;border-color:var(--ub2)!important;color:var(--navy)!important}
nav a:hover,nav button.proj-btn:hover,body.mission nav.pill a:hover,.station-tab:hover,button:hover,.btn:hover,.mbtn:hover,.qs-card-btn:hover,.card-chip:hover,.opt:hover{background:var(--u2)!important;color:var(--navy)!important}
nav a.tab-on,nav button.proj-btn.on,button.primary,button.sel,.chips button.sel,.opt.sel,.card-chip.current,#slotPop .popsecs button.sel,.actpop-start,.slotpop-ansbtn,.culture-explain-chevron,.room-pick a.on{background:var(--u3)!important;border:1px solid var(--ub2)!important;color:var(--navy)!important;font-weight:800!important;box-shadow:inset 0 -3px 0 var(--accentline),0 3px 10px rgba(85,101,124,.12)!important}
.station-tab{background:linear-gradient(135deg,#fff,var(--sc-soft,#efe9fb))!important;border-color:color-mix(in srgb,var(--sc,#7c5cbf) 52%,#fff)!important;color:var(--navy)!important}
.station-tab.active{background:linear-gradient(135deg,#fff,var(--sc-soft,#efe9fb) 45%,color-mix(in srgb,var(--sc,#7c5cbf) 42%,#fff))!important;color:var(--navy)!important;box-shadow:inset 0 -3px 0 var(--sc,#7c5cbf),0 3px 10px rgba(85,101,124,.12)!important}
/* 按鈕：一般淺漸層、主要/選中較深、編輯鈕低調、圖示紫 */
button,.btn,.mbtn,.qs-card-btn,.card-chip,.opt,.icon-btn,.room-name-btn,.chips button,#slotPop .popsecs button{background:var(--u1)!important;border:1px solid var(--ub)!important;color:var(--navy)!important}
.mbtn,.btn{min-height:44px}
.mbtn.ghost,.btn.ghost,.mbtn.danger,.btn.danger{background:linear-gradient(135deg,#fff,color-mix(in srgb,var(--accent,#7c5cbf) 6%,#fff))!important;border:1px solid var(--ub)!important;color:var(--slate)!important;box-shadow:none!important}
.task-btns button:not(.primary),.qtools button,#act .qtools button,#act #patterns .task-btns button,#pop .exhead button,.ordedit button,#catEdit button,.vocrow button,.ordtok button,.meditor button,.editor button,#deckTools button,#act .patbtns button.pat-tool{background:linear-gradient(135deg,rgba(255,255,255,.85),color-mix(in srgb,var(--accent,#7c5cbf) 7%,#fff))!important;border:1px solid var(--ub)!important;color:var(--slate)!important;box-shadow:none!important}
.imgbtn,#act .imgbtn{background:var(--u2)!important;border:1px solid var(--ub)!important;color:var(--icon)!important}
.icon-btn{color:var(--icon)!important}
.culture-explain-chevron{color:var(--icon)!important}
.chips button,.opt,.card-chip{display:inline-flex;align-items:center;justify-content:center;min-height:38px;line-height:1.25}
.opt-row,.card-chips,.chips{align-items:center}
.deck-actions button{min-height:44px}
.qnav button,.qtools button,.patbtns button,#slotBtns button{box-sizing:border-box}
button.x,#pop .x,#sentPop .x,#vidPop .x,#dlgPop .x,#slotPop .x{background:linear-gradient(135deg,#fff,var(--accentsoft2))!important;border:1px solid var(--ub2)!important;color:var(--icon)!important}
.card-chip.done::after{color:var(--icon)!important}
/* 課文色框與語序膠囊：同色系深淺，不輪色 */
span.tok,button.tok{background:var(--u2)!important;border:1px solid var(--ub)!important;color:var(--navy)!important}
span.tok:hover,span.tok:active,button.tok:hover{box-shadow:inset 0 -3px 0 var(--accentline),0 3px 10px rgba(85,101,124,.14)!important}
.sent .g .tok,#sentPop .g .tok,#vidPop .g .tok{display:inline-flex;align-items:center;justify-content:center;box-sizing:border-box}
#ansBox button.tok{background:var(--u3)!important;border-color:var(--ub2)!important;box-shadow:inset 0 -3px 0 rgba(85,101,124,.18),0 3px 10px rgba(85,101,124,.10)!important}
button.tok.right{background:linear-gradient(135deg,color-mix(in srgb,var(--accent,#7c5cbf) 30%,#fff),color-mix(in srgb,var(--accent,#7c5cbf) 48%,#fff))!important;border-color:var(--ub2)!important;color:var(--navy)!important;box-shadow:inset 0 0 0 1.5px var(--accent,#7c5cbf)!important}
button.tok.wrong{background:#fff!important;border:1.5px dashed #aeb8c6!important;color:#8a97a8!important;text-decoration:line-through}
.ansbox{background:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 10%,#fff))!important;border-color:var(--ub)!important}
.ansbox.dragover{background:var(--u2)!important}
.ordtok,.vocrow{background:var(--u1)!important;border:1px solid var(--ub)!important}
/* 卡片與內容框 */
.sent{background:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 9%,#fff))!important;border:1px solid var(--ub)!important}
.sent .g{color:var(--navy)!important}.sent .z{color:var(--slate)!important}
.card{height:100%;box-sizing:border-box;background:linear-gradient(160deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 12%,#fff))!important;border:1px solid var(--ub)!important}
.card .w{color:var(--navy)!important}
.card img,.card .noimg,#pop .noimg,#slotPop .noimg,.vph,.vwrap{background:linear-gradient(150deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 14%,#fff))!important;color:var(--slate)!important}
.qa,.patex,.cat,.details,details,.ordedit,.empty,.meditor,.editor,.edit-card,.script-box,.room-name-box,#pop .ex{background:linear-gradient(140deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 10%,#fff))!important;border:1px solid var(--ub)!important;color:var(--slate)!important}
.qa .g,.patex .g,#pop .ex .g,#pop .word{color:var(--navy)!important}
.qa .z,.patex .z,#pop .ex .z{color:var(--slate)!important}
#pop .ex .lab{color:var(--icon)!important}
input[type=text],input:not([type]),textarea,select,.mfield input,.mfield textarea,.mfield select,.field input,.field textarea,.field select,#catEdit input,.sent input,.ordedit input[type=text],#pop .exedit input[type=text],.room-name-box input,.script-line select,.line input,.script-line input{background:linear-gradient(180deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 5%,#fff))!important;color:var(--navy)!important;border-color:var(--ub)!important}
.toggle-row input{accent-color:var(--icon)!important}
/* 對話說話者：同色系深淺五階，主講者 r0 淺 / r1 深，r3/r4 虛線邊再分 */
.line .g,.script-line .g{color:var(--navy)!important}
.line .z,.line .t,.script-line .t{color:var(--slate)!important}
.line.r0{background:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 8%,#fff))!important;border-left:4px solid color-mix(in srgb,var(--accent,#7c5cbf) 45%,#fff)!important}
.line.r0 .role{background:linear-gradient(135deg,#fff,color-mix(in srgb,var(--accent,#7c5cbf) 20%,#fff))!important;border:1px solid var(--ub);color:var(--navy)!important}
.line.r1{background:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 22%,#fff))!important;border-left:4px solid var(--accent,#7c5cbf)!important}
.line.r1 .role{background:linear-gradient(135deg,color-mix(in srgb,var(--accent,#7c5cbf) 42%,#fff),color-mix(in srgb,var(--accent,#7c5cbf) 58%,#fff))!important;border:1px solid var(--ub2);color:var(--navy)!important}
.line.r2{background:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 32%,#fff))!important;border-left:4px solid color-mix(in srgb,var(--accent,#7c5cbf) 80%,#333876)!important}
.line.r2 .role{background:linear-gradient(135deg,color-mix(in srgb,var(--accent,#7c5cbf) 62%,#fff),var(--accent,#7c5cbf))!important;border:1px solid var(--ub2);color:#fff!important}
.line.r3{background:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 15%,#fff))!important;border-left:4px dashed color-mix(in srgb,var(--accent,#7c5cbf) 65%,#fff)!important}
.line.r3 .role{background:linear-gradient(135deg,#fff,color-mix(in srgb,var(--accent,#7c5cbf) 32%,#fff))!important;border:1px dashed var(--ub2);color:var(--navy)!important}
.line.r4{background:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 27%,#fff))!important;border-left:4px dashed var(--accent,#7c5cbf)!important}
.line.r4 .role{background:linear-gradient(135deg,color-mix(in srgb,var(--accent,#7c5cbf) 50%,#fff),color-mix(in srgb,var(--accent,#7c5cbf) 66%,#fff))!important;border:1px dashed var(--ub2);color:var(--navy)!important}
.role,.role-tag{display:inline-flex!important;align-items:center;justify-content:center;min-height:28px;box-sizing:border-box}
.line{background:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 10%,#fff))!important}
.role{background:var(--u2)!important;border:1px solid var(--ub);color:var(--navy)!important}
.script-line{background:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 12%,#fff))!important;border-left:4px solid color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 60%,#fff)!important}
.script-line .role-tag{background:linear-gradient(135deg,#fff,color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 30%,#fff))!important;border:1px solid color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 50%,#fff)!important;color:var(--navy)!important}
/* 彈窗 */
#pop .box,#sentPop .box,#vidPop .box,#dlgPop .box,#slotPop .box{background:linear-gradient(160deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 9%,#fff))!important}
#dlgPop .box{border-left:6px solid var(--ub2)!important}
#dlgPop .rolepill{background:var(--u3)!important;border:1px solid var(--ub2)!important;color:var(--navy)!important}
#dlgPop .g{color:var(--navy)!important}#dlgPop .z{color:var(--slate)!important}
#pop .popnav,#sentPop .popnav,#vidPop .popnav,#dlgPop .popnav,#slotPop .popnav{background:linear-gradient(180deg,rgba(255,255,255,.55),color-mix(in srgb,var(--accent,#7c5cbf) 10%,#fff))!important}
#pop .popnav button,#sentPop .popnav button,#vidPop .popnav button,#dlgPop .popnav button,#slotPop .popnav button{flex:1;max-width:220px}
#slotPop .actpop-card{background:linear-gradient(150deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 12%,#fff))!important;border-color:var(--ub)!important}
#slotPop .actpop-title,#slotPop .actpop-formula,#slotPop .actpop-ex .g{color:var(--navy)!important}
#slotPop .actpop-sub,#slotPop .actpop-ex .z{color:var(--slate)!important}
/* 綜合任務：站內只用該站單元色系深淺 */
.journey,.discuss-box,.culture-explain,.howto{background:linear-gradient(150deg,#ffffff,color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 10%,#fff))!important;border:1px solid color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 40%,#fff)!important;color:var(--slate)!important}
.journey h2,.discuss-box h3,.culture-explain h3,.howto h3{color:var(--navy)!important}
.station-dot{background:linear-gradient(135deg,#fff,var(--sc-soft,#efe9fb) 60%,color-mix(in srgb,var(--sc,#7c5cbf) 30%,#fff))!important;border-color:color-mix(in srgb,var(--sc,#7c5cbf) 58%,#fff)!important}
.station-btn.active .station-dot{background:linear-gradient(135deg,#fff,var(--sc-soft,#efe9fb) 35%,color-mix(in srgb,var(--sc,#7c5cbf) 46%,#fff))!important;box-shadow:inset 0 -3px 0 var(--sc,#7c5cbf),0 4px 14px rgba(85,101,124,.16)!important}
.station-name{color:var(--navy)!important}.station-unit,.station-progress{color:#6b7a90!important}
.station-stamp{background:linear-gradient(135deg,#fff,color-mix(in srgb,var(--sc,#7c5cbf) 38%,#fff))!important;border:1px solid color-mix(in srgb,var(--sc,#7c5cbf) 55%,#fff);color:var(--navy)!important}
.all-stamps{background:linear-gradient(90deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 22%,#fff))!important;color:var(--navy)!important;border:1px solid var(--ub)!important}
.deck-zone{background:linear-gradient(150deg,#ffffff,var(--sc-soft,#efe9fb) 70%)!important;border:1px solid color-mix(in srgb,var(--sc,#7c5cbf) 38%,#fff)!important}
.task-card{background:linear-gradient(160deg,#ffffff,var(--sc-soft,#efe9fb) 135%)!important;border:2px solid color-mix(in srgb,var(--sc,#7c5cbf) 48%,#fff)!important;color:var(--slate)!important}
.task-card h3{color:var(--navy)!important}
.task-card .gloss{background:linear-gradient(140deg,#ffffff,color-mix(in srgb,var(--sc-soft,#efe9fb) 78%,#fff))!important;border:1px solid color-mix(in srgb,var(--sc,#7c5cbf) 32%,#fff)}
.task-card .gloss .g{color:var(--navy)!important}.task-card .gloss .t{color:var(--slate)!important}
.task-card::before,.journey-track::before{background:linear-gradient(90deg,color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 35%,#fff),color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 55%,#fff))!important}
.card-type,.discuss-tag{display:inline-flex;align-items:center;justify-content:center;min-height:28px;background:linear-gradient(135deg,#fff,color-mix(in srgb,var(--sc,#7c5cbf) 34%,#fff) 60%,color-mix(in srgb,var(--sc,#7c5cbf) 48%,#fff))!important;border:1px solid color-mix(in srgb,var(--sc,#7c5cbf) 55%,#fff);color:var(--navy)!important}
.card-type.culture{background:linear-gradient(135deg,#fff,color-mix(in srgb,var(--sc,#7c5cbf) 34%,#fff))!important;border-color:color-mix(in srgb,var(--sc,#7c5cbf) 52%,#fff)!important;color:var(--icon)!important}
.done-badge{background:linear-gradient(135deg,#fff,var(--sc-soft,#efe9fb))!important;border-color:color-mix(in srgb,var(--sc,#7c5cbf) 58%,#fff)!important;color:var(--navy)!important}
.cat-box{height:100%;box-sizing:border-box;background:linear-gradient(150deg,#ffffff,color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 12%,#fff))!important;border:1px solid color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 45%,#fff)!important;color:var(--slate)!important}
.cat-box h3{color:var(--navy)!important}
.culture-card{height:100%;box-sizing:border-box;background:linear-gradient(155deg,#ffffff,var(--sc-soft,#efe9fb) 140%)!important;border:1px solid color-mix(in srgb,var(--sc,#7c5cbf) 40%,#fff)!important;border-top:6px solid color-mix(in srgb,var(--sc,#7c5cbf) 52%,#fff)!important;color:var(--slate)!important}
.culture-card h3{color:var(--navy)!important}
.culture-card .qs{background:linear-gradient(140deg,#ffffff,color-mix(in srgb,var(--sc-soft,#efe9fb) 80%,#fff))!important;border:1px solid color-mix(in srgb,var(--sc,#7c5cbf) 30%,#fff)}
body:has(>main.mwrap){background:linear-gradient(160deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 10%,#fff))!important;background-attachment:fixed}
/* 入口頁：每張單元卡＝該單元色系（.u1-.u5 於 portal 內依冊設定），數字/箭頭紫 */
.pcard{min-height:150px;color:var(--slate)!important}
.pcard h2{color:var(--navy)!important}.pcard p{color:var(--slate)!important}
.pcard b{color:var(--pc,var(--icon))!important}
.pcard .num{background:linear-gradient(160deg,rgba(255,255,255,.72),rgba(255,255,255,.28))!important}
.pcard .digit{color:var(--pc,var(--icon))!important}
.pcard.u6{background:linear-gradient(120deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 18%,#fff) 48%,color-mix(in srgb,var(--accent,#7c5cbf) 38%,#fff))!important}
.phead h1{color:var(--navy)!important}.phead h1 .book-name{color:var(--icon)!important}
.phead .subtitle{color:var(--slate)!important}
@media(max-width:640px){.pcard{min-height:132px}.hero-meta span{min-height:36px}}
/* 2026-12-26 圖片填滿統一（第7-10冊）：裝飾 hero 用 cover 填滿統一 1100/523 框、無左右留白；
   老師上傳手語圖用 contain 不裁主體，框統一比例且底色配圖的白底，留白與圖融為一體不露邊 */
.hero img,.hero-img,.mhero .hero-img,.phead .hero-img{display:block;width:100%!important;height:auto!important;aspect-ratio:1100/523!important;object-fit:cover!important;object-position:center!important;box-sizing:border-box}
.card img{display:block;width:100%!important;height:auto!important;aspect-ratio:1/1!important;object-fit:contain!important;object-position:center!important;background:#fff!important;box-sizing:border-box}
.card .noimg{aspect-ratio:1/1!important;box-sizing:border-box}
.slotimg{display:block;width:100%!important;height:auto!important;max-height:none!important;aspect-ratio:1/1!important;object-fit:contain!important;object-position:center!important;background:#fff!important;border:1px solid var(--line,#e3dee9)!important;box-sizing:border-box}
.slotimgcol .empty{aspect-ratio:1/1;display:grid;place-items:center;box-sizing:border-box}
#pop img,#slotPop img{object-fit:contain!important;object-position:center!important;background:#fff!important;border:1px solid var(--line,#e3dee9);box-sizing:border-box}
#lb img{width:auto;height:auto;object-fit:contain;object-position:center;background:#fff;box-sizing:border-box}
"""

# 單元背景漸層自選（2026-12-27 使用者：第9冊每一個單元都要可以改背景漸層
# 顏色及方向，清爽/溫柔/浪漫/可愛/清新）：比照入口頁 🎨背景選單，只做
# 顏色＋方向、不加飄落效果（上課不分心）。預設「本單元色系」維持原背景；
# 每個單元（1-5＋綜合任務）各自保存在這台裝置，互不影響。入口頁不套用。
UNIT_BG_CSS = r"""
html body{background:transparent!important}
html{background:#ffffff}
html body::before{content:"";position:fixed;inset:-14%;z-index:-1;pointer-events:none;
background:radial-gradient(ellipse 55% 42% at 12% 16%,var(--ubglow1),transparent 72%),radial-gradient(ellipse 55% 46% at 52% 28%,var(--ubglow2),transparent 74%),radial-gradient(ellipse 55% 44% at 88% 84%,var(--ubglow3),transparent 74%),linear-gradient(var(--ubdir,135deg),var(--ubg1) 0%,var(--ubg4) 22%,var(--ubg2) 45%,var(--ubg3) 68%,var(--ubg5) 86%,var(--ubg4) 100%)}
html[data-unitbgdir="auto"] body::before{animation:unitBgFlow 24s ease-in-out infinite alternate;will-change:transform}
@keyframes unitBgFlow{0%{transform:translate3d(-2.5%,-1.5%,0)}50%{transform:translate3d(0,0,0)}100%{transform:translate3d(2.5%,1.5%,0)}}
body{--ubg1:color-mix(in srgb,var(--accent,#7c5cbf) 11%,#fff);--ubg2:#ffffff;--ubg3:color-mix(in srgb,var(--accent,#7c5cbf) 17%,#fff);--ubg4:color-mix(in srgb,var(--accent,#7c5cbf) 8%,#fff);--ubg5:color-mix(in srgb,var(--accent,#7c5cbf) 13%,#fff);--ubglow1:color-mix(in srgb,var(--accent,#7c5cbf) 20%,transparent);--ubglow2:rgba(255,252,230,.5);--ubglow3:color-mix(in srgb,var(--accent,#7c5cbf) 16%,transparent)}
html[data-unitbgpalette="rainbow"] body{--ubg1:#dff7e8;--ubg2:#e3f0fc;--ubg3:#fde8f1;--ubg4:#fdf3d7;--ubg5:#e9e2fb;--ubglow1:rgba(176,249,194,.55);--ubglow2:rgba(170,225,248,.55);--ubglow3:rgba(251,214,228,.55)}
html[data-unitbgpalette="mint"] body{--ubg1:#dcf7e8;--ubg2:#fdf6da;--ubg3:#d9f2e4;--ubg4:#d3ecfb;--ubg5:#e6f7ee;--ubglow1:rgba(168,240,198,.6);--ubglow2:rgba(253,240,201,.55);--ubglow3:rgba(170,225,248,.5)}
html[data-unitbgpalette="dream"] body{--ubg1:#e2ecfd;--ubg2:#e9e2fb;--ubg3:#fde8f1;--ubg4:#ddd6f7;--ubg5:#e3f0fc;--ubglow1:rgba(170,205,248,.55);--ubglow2:rgba(205,182,239,.55);--ubglow3:rgba(251,214,228,.5)}
html[data-unitbgpalette="sunset"] body{--ubg1:#fdf3d7;--ubg2:#fdeeda;--ubg3:#fdeedd;--ubg4:#f3eafd;--ubg5:#fff6e3;--ubglow1:rgba(253,224,168,.6);--ubglow2:rgba(251,205,190,.5);--ubglow3:rgba(226,212,247,.5)}
html[data-unitbgpalette="ocean"] body{--ubg1:#dcf7ec;--ubg2:#d9f0fb;--ubg3:#e2ecfd;--ubg4:#d9f2e4;--ubg5:#eef6ff;--ubglow1:rgba(168,240,214,.6);--ubglow2:rgba(150,220,245,.55);--ubglow3:rgba(190,215,250,.5)}
html[data-unitbgdir="diag"]{--ubdir:135deg}html[data-unitbgdir="diag2"]{--ubdir:225deg}html[data-unitbgdir="horiz"]{--ubdir:90deg}html[data-unitbgdir="vert"]{--ubdir:180deg}html[data-unitbgdir="auto"]{--ubdir:115deg}
.unit-topbar{position:relative;display:flex;align-items:center;justify-content:space-between;gap:8px;max-width:880px;margin:10px auto 2px;padding:0 14px;box-sizing:border-box;z-index:60}
body.mission .unit-topbar{max-width:1080px}
.unit-topbar>a{margin:0!important}
.unit-bgbtn{display:inline-flex;align-items:center;gap:4px;min-height:32px;padding:5px 11px;border-radius:999px;border:1px solid var(--ub)!important;background:linear-gradient(120deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 8%,#fff) 55%,color-mix(in srgb,var(--accent,#7c5cbf) 14%,#fff))!important;color:#333876!important;font-family:inherit;font-size:13.5px;font-weight:700;line-height:1.35;cursor:pointer;box-shadow:0 3px 10px rgba(85,101,124,.10);white-space:nowrap}
.unit-bgbtn .caret{font-size:9px;color:var(--icon)}
.unit-bgmenu{position:fixed;z-index:1200;width:min(284px,calc(100vw - 24px));max-height:calc(100dvh - 76px);overflow-y:auto;overscroll-behavior:contain;background:linear-gradient(135deg,rgba(255,255,255,.98),color-mix(in srgb,var(--accent,#7c5cbf) 7%,#fff));border:2px solid var(--ub);border-radius:20px;box-shadow:0 18px 44px rgba(62,67,119,.24);padding:10px;display:none;box-sizing:border-box}
.unit-bgmenu.open{display:block}
.unit-bgmenu .mgh{font-size:12px;font-weight:800;color:var(--icon);letter-spacing:.08em;margin:6px 8px 5px}
.unit-bgmenu .mgh:first-child{margin-top:2px}
.unit-bgmenu .mopt{display:flex;align-items:center;gap:8px;width:100%;text-align:left;border:1px solid transparent;background:transparent!important;border-radius:13px;padding:8px 10px;font-family:inherit;font-size:15px;font-weight:700;color:#4b586b!important;cursor:pointer;box-shadow:none!important;box-sizing:border-box}
.unit-bgmenu .mopt:hover,.unit-bgmenu .mopt:focus-visible{background:linear-gradient(135deg,#eef6fe,#d6e9fa)!important;outline:none}
.unit-bgmenu .mopt .chk{flex:0 0 auto;width:22px;height:22px;border-radius:50%;border:2px solid var(--ub);background:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 12%,#fff));color:transparent;font-size:13px;font-weight:900;display:flex;align-items:center;justify-content:center;line-height:1}
.unit-bgmenu .mopt.sel{background:linear-gradient(135deg,#eefaf2,#fff3e2)!important;border-color:var(--ub2);color:#343a85!important}
.unit-bgmenu .mopt.sel .chk{background:linear-gradient(135deg,#dcf7e8,#a9e8c6);border-color:#9fdcc0;color:#333876}
.unit-bgmenu .sw{flex:0 0 auto;width:38px;height:20px;border-radius:999px;border:1px solid rgba(255,255,255,.9);box-shadow:inset 0 0 0 1px rgba(93,110,130,.15)}
.unit-bgmenu .msep{height:1px;background:linear-gradient(90deg,var(--ub),#d6e9fa,var(--ub));margin:8px 4px 2px}
.unit-bgmenu .mnote{margin:8px 8px 2px;font-size:12px;color:#93a0af;line-height:1.6}
@media(prefers-reduced-motion:reduce){html[data-unitbgdir="auto"] body::before{animation:none!important}}
@media(max-width:640px){.unit-bgbtn{font-size:12.5px;padding:5px 9px}}
"""

def unit_bg_head(key):
    return ('<script>try{var b=JSON.parse(localStorage.getItem("'+key+'")||"{}");'
            'document.documentElement.dataset.unitbgpalette=["unit","rainbow","mint","dream","sunset","ocean"].indexOf(b.palette)>=0?b.palette:"unit";'
            'document.documentElement.dataset.unitbgdir=["auto","diag","diag2","horiz","vert"].indexOf(b.dir)>=0?b.dir:"diag"}'
            'catch(e){document.documentElement.dataset.unitbgpalette="unit";document.documentElement.dataset.unitbgdir="diag"}</script>')

UNIT_BG_MENU = ('<button type="button" class="unit-bgbtn" id="unitBgBtn" aria-label="背景漸層顏色與方向" title="背景顏色／方向" aria-haspopup="menu" aria-expanded="false">'
 '<span id="unitBgLabel">🎨背景</span><span class="caret">▼</span></button></div>'
 '<div class="unit-bgmenu" id="unitBgMenu" role="menu" aria-label="背景漸層顏色與方向">'
 '<div class="mgh">背景顏色</div>'
 '<button type="button" class="mopt" role="menuitemradio" aria-checked="false" data-kind="palette" data-mode="unit"><span class="chk">✓</span><span class="sw" style="background:linear-gradient(90deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 22%,#fff),color-mix(in srgb,var(--accent,#7c5cbf) 38%,#fff))"></span>🎨 本單元色系</button>'
 '<button type="button" class="mopt" role="menuitemradio" aria-checked="false" data-kind="palette" data-mode="rainbow"><span class="chk">✓</span><span class="sw" style="background:linear-gradient(90deg,#dff7e8,#e3f0fc,#fde8f1,#fdf3d7,#e9e2fb)"></span>🌈 浪漫彩虹</button>'
 '<button type="button" class="mopt" role="menuitemradio" aria-checked="false" data-kind="palette" data-mode="mint"><span class="chk">✓</span><span class="sw" style="background:linear-gradient(90deg,#dcf7e8,#fdf6da,#d3ecfb)"></span>🌿 薄荷清晨</button>'
 '<button type="button" class="mopt" role="menuitemradio" aria-checked="false" data-kind="palette" data-mode="dream"><span class="chk">✓</span><span class="sw" style="background:linear-gradient(90deg,#e2ecfd,#e9e2fb,#fde8f1)"></span>💜 藍紫夢境</button>'
 '<button type="button" class="mopt" role="menuitemradio" aria-checked="false" data-kind="palette" data-mode="sunset"><span class="chk">✓</span><span class="sw" style="background:linear-gradient(90deg,#fdf3d7,#fdeeda,#f3eafd)"></span>🌇 奶油暖陽</button>'
 '<button type="button" class="mopt" role="menuitemradio" aria-checked="false" data-kind="palette" data-mode="ocean"><span class="chk">✓</span><span class="sw" style="background:linear-gradient(90deg,#dcf7ec,#d9f0fb,#e2ecfd)"></span>🌊 綠藍清新</button>'
 '<div class="msep"></div><div class="mgh">漸層方向</div>'
 '<button type="button" class="mopt" role="menuitemradio" aria-checked="false" data-kind="dir" data-mode="auto"><span class="chk">✓</span>🔄 自動流動</button>'
 '<button type="button" class="mopt" role="menuitemradio" aria-checked="false" data-kind="dir" data-mode="diag"><span class="chk">✓</span>↘ 左上 → 右下</button>'
 '<button type="button" class="mopt" role="menuitemradio" aria-checked="false" data-kind="dir" data-mode="diag2"><span class="chk">✓</span>↙ 右上 → 左下</button>'
 '<button type="button" class="mopt" role="menuitemradio" aria-checked="false" data-kind="dir" data-mode="horiz"><span class="chk">✓</span>→ 左 → 右</button>'
 '<button type="button" class="mopt" role="menuitemradio" aria-checked="false" data-kind="dir" data-mode="vert"><span class="chk">✓</span>↓ 上 → 下</button>'
 '<p class="mnote">顏色與方向選好會自動保存，下次打開這個單元還是這個背景（保存在這台裝置，每個單元各自保存）。</p></div>')

def unit_bg_js(key):
    return ('<script>(function(){'
     'var PAL={unit:"🎨本單元色系",rainbow:"🎨浪漫彩虹",mint:"🎨薄荷清晨",dream:"🎨藍紫夢境",sunset:"🎨奶油暖陽",ocean:"🎨綠藍清新"};'
     'var DIR={auto:"自動流動",diag:"左上→右下",diag2:"右上→左下",horiz:"左→右",vert:"上→下"};'
     'var btn=document.getElementById("unitBgBtn"),menu=document.getElementById("unitBgMenu"),label=document.getElementById("unitBgLabel");'
     'if(!btn||!menu)return;'
     'function sync(){var p=document.documentElement.dataset.unitbgpalette||"unit",d=document.documentElement.dataset.unitbgdir||"diag";'
     'label.textContent=PAL[p]||PAL.unit;btn.title="背景："+(PAL[p]||PAL.unit)+"・"+(DIR[d]||DIR.diag);'
     'menu.querySelectorAll(".mopt").forEach(function(o){var on=o.dataset.kind==="palette"?o.dataset.mode===p:o.dataset.mode===d;'
     'o.classList.toggle("sel",on);o.setAttribute("aria-checked",on?"true":"false");});}'
     'function save(){try{localStorage.setItem("'+key+'",JSON.stringify({palette:document.documentElement.dataset.unitbgpalette,dir:document.documentElement.dataset.unitbgdir}));}catch(e){}}'
     'function close(){menu.classList.remove("open");btn.setAttribute("aria-expanded","false");}'
     'function open(){sync();menu.classList.add("open");btn.setAttribute("aria-expanded","true");'
     'var r=btn.getBoundingClientRect(),w=menu.offsetWidth;'
     'menu.style.top=(r.bottom+8)+"px";menu.style.left=Math.max(12,Math.min(r.right-w,window.innerWidth-w-12))+"px";}'
     'btn.onclick=function(e){e.stopPropagation();menu.classList.contains("open")?close():open();};'
     'menu.querySelectorAll(".mopt").forEach(function(o){o.onclick=function(){'
     'if(o.dataset.kind==="palette")document.documentElement.dataset.unitbgpalette=o.dataset.mode;'
     'else document.documentElement.dataset.unitbgdir=o.dataset.mode;save();sync();};});'
     'document.addEventListener("click",function(e){if(menu.classList.contains("open")&&!menu.contains(e.target)&&!btn.contains(e.target))close();});'
     'document.addEventListener("keydown",function(e){if(e.key==="Escape"&&menu.classList.contains("open")){close();btn.focus();}});'
     'window.addEventListener("scroll",function(){if(menu.classList.contains("open"))close();},{passive:true});'
     'window.addEventListener("resize",function(){if(menu.classList.contains("open"))close();});'
     'menu.addEventListener("scroll",function(e){e.stopPropagation();},{passive:true});'
     'sync();})();</script>')

# 詞彙彈窗一屏預算（2026-12-26，第9冊單元1-5＋綜合任務）：彈窗固定在螢幕內，
# 標題/例句/導覽先保留高度，圖片只用剩餘空間（flex + contain，不裁圖、不捲動）。
VOCAB_POP_FIT_CSS = r"""
#pop{padding:8px!important;box-sizing:border-box}
#pop .box{display:flex;flex-direction:column;width:min(720px,calc(100vw - 16px));height:auto;max-height:calc(100vh - 16px);max-height:calc(100dvh - 16px);padding:10px 12px;overflow:hidden!important}
#pop .box .badge2{align-self:center;flex:0 0 auto;min-height:26px!important;padding:2px 14px;font-size:13px;line-height:1.35}
#pop .box .word{flex:0 0 auto;font-size:clamp(28px,4.5vw,36px);line-height:1.15;margin:4px 48px 6px}
#pop .box #popbody{flex:0 1 auto;min-height:38px;display:flex;flex-direction:column}
#pop .box #popbody img{flex:0 1 auto;min-height:0;width:100%;height:min(48vh,calc(100vh - 340px))!important;height:min(48dvh,calc(100dvh - 340px))!important;max-height:none!important;object-fit:contain!important}
#pop .box #popbody .noimg{flex:0 1 auto;min-height:0;height:min(48vh,calc(100vh - 340px));height:min(48dvh,calc(100dvh - 340px));display:grid;place-items:center;padding:16px}
#pop .box .imgtools{flex:0 0 auto;justify-content:center;margin-top:6px;min-height:32px}
#pop .box .imgbtn{height:32px;min-height:32px!important;padding:0 14px!important;font-size:12.5px!important}
#pop .box .ex{flex:0 0 auto;margin-top:6px;padding:8px 12px;overflow:hidden}
#pop .box .exhead{flex-wrap:nowrap}
#pop .box .exhead button{height:30px;min-height:30px;padding:0 10px;font-size:12.5px}
#pop .box .ex .g{font-size:clamp(19px,3vw,22px);line-height:1.3;margin-top:2px}
#pop .box .ex .z{font-size:clamp(15px,2.4vw,17px);line-height:1.35;margin-top:2px}
#pop .box .exmsg{margin:2px 0 0;line-height:1.3}
#pop .box .exmsg:empty{display:none}
#pop .box .exedit{margin-top:4px}
#pop .box .exedit label{margin:4px 0 2px;font-size:12.5px;line-height:1.3}
#pop .box .exedit input[type=text]{font-size:16px;padding:6px 9px}
#pop .box .ex:has(.exedit:not([style*="display: none"]))>.g,#pop .box .ex:has(.exedit:not([style*="display: none"]))>.z{display:none}
#pop .box .popnav{position:static;flex:0 0 auto;margin-top:6px;padding:0}
#pop .box .popnav button{min-height:42px;padding:6px 14px;font-size:16px}
#pop .box .x{top:8px;right:8px;width:40px;height:40px}
body.proj-big #pop .box .word{font-size:clamp(34px,5vw,44px)}
body.proj-big #pop .box .ex .g{font-size:clamp(22px,3.4vw,28px);line-height:1.3}
body.proj-big #pop .box .ex .z{font-size:clamp(17px,2.8vw,21px);line-height:1.35}
@media(max-width:640px){
#pop{padding:6px!important}
#pop .box{width:calc(100vw - 12px);max-height:calc(100vh - 12px);max-height:calc(100dvh - 12px);padding:8px 10px;border-radius:20px}
#pop .box .word{font-size:30px;margin:3px 44px 5px}
#pop .box #popbody img,#pop .box #popbody .noimg{height:min(40vh,calc(100vh - 330px))!important;height:min(40dvh,calc(100dvh - 330px))!important}
#pop .box .ex{padding:7px 10px}
#pop .box .ex .g{font-size:20px}
#pop .box .ex .z{font-size:16px}
#pop .box .popnav button{min-height:42px;font-size:15.5px}
#pop .box .x{top:7px;right:7px;width:38px;height:38px}
}
@media(max-height:620px){
#pop .box{max-height:calc(100vh - 12px);max-height:calc(100dvh - 12px);padding:7px 10px}
#pop .box #popbody img,#pop .box #popbody .noimg{height:min(38vh,calc(100vh - 300px))!important;height:min(38dvh,calc(100dvh - 300px))!important}
#pop .box .badge2{min-height:23px!important;font-size:12px}
#pop .box .word{font-size:26px;margin:2px 42px 4px}
#pop .box .imgtools{margin-top:4px;min-height:28px}
#pop .box .imgbtn{height:28px;min-height:28px!important}
#pop .box .ex{margin-top:4px;padding:6px 10px}
#pop .box .exhead button{height:27px;min-height:27px}
#pop .box .ex .g{font-size:18px}
#pop .box .ex .z{font-size:14.5px}
#pop .box .popnav{margin-top:4px}
#pop .box .popnav button{min-height:38px}
body.proj-big #pop .box .word{font-size:32px}
body.proj-big #pop .box .ex .g{font-size:21px}
body.proj-big #pop .box .ex .z{font-size:16px}
}
@media(max-height:470px){
#pop .box .badge2{display:none!important}
#pop .box .word{font-size:23px}
#pop .box .ex .g{font-size:16.5px}
#pop .box .ex .z{font-size:13.5px}
#pop .box .popnav button{min-height:34px;font-size:14px}
}
"""

# 第9冊全冊字體與按鍵框大小一致（2026-12-26 使用者指定）：單元1比照第8冊單元1，
# 單元2–5與綜合任務跟隨單元1，不再套用先前的清爽縮小尺寸覆寫。

# 全單元標題卡格式統一（2026-12-26 使用者指定，以單元1為準）：刪「臺灣手語・第九冊」標籤，
# 教室徽章改放卡片左上、標題間距收整齊。
# 字體與按鍵框大小比照第8冊單元1：此處只保留版面位置，不覆寫字體/按鈕尺寸。
UNIT_HERO_CSS = r"""
.hero-card{padding:20px 22px 18px!important;border-radius:22px!important}
.hero-card .room-badge{margin:0 0 10px!important;display:inline-flex!important;align-items:center!important}
.hero-card h1{margin:0 0 6px!important}
.hero-card .sub{line-height:1.75!important}
/* 單元1影片：Google Drive 按鈕移入占位框（位置保留，尺寸比照第8冊單元1） */
#video .vph{flex-direction:column!important;gap:12px!important}
#video .vid-btns{display:flex!important;flex-wrap:wrap!important;gap:6px!important;margin-top:8px!important}
#video a.drive-in-ph{text-decoration:none!important}
@media(max-width:640px){
.hero-card{padding:17px 16px 15px!important;border-radius:20px!important}
.hero-card .room-badge{margin-bottom:9px!important}
.hero-card h1{margin:0 0 5px!important}
}
"""


# 單元1影片按鈕同列＋刪 LESSON TEXT（2026-12-27 使用者指定，只套單元1）
# 按鍵框依字體大小貼合（不拉滿等寬）；課文三鈕與「課文」標題同一橫列；
# 填滿只代表目前選中/進行中：隱藏中文中、編輯中、剛還原、已點的影片鈕
# 深色填滿＋白字＋✓，未選維持白底淡框，一眼分辨狀態。
UNIT1_VIDEO_CSS = r"""
html body #video .vid-btns{flex-wrap:nowrap!important;gap:6px!important;justify-content:flex-start!important}
html body #video .vid-btns .vid-btn,html body #video a.drive-in-ph .vid-btn{flex:0 1 auto!important;width:auto!important;min-width:0!important;height:34px!important;min-height:34px!important;padding:0 14px!important;margin:0!important;font-size:14px!important;line-height:1!important;white-space:nowrap!important}
html body #lesson .lesson-head{display:flex!important;flex-wrap:wrap!important;align-items:center!important;gap:6px 8px!important;margin-bottom:10px!important}
html body #lesson .lesson-head .sec-head{flex:0 0 auto!important;margin:0!important}
html body #lesson .lesson-head .sec-head h2{margin:0!important;line-height:1.15!important;white-space:nowrap!important}
html body #lesson .lesson-btns{flex:0 1 auto!important;display:flex!important;flex-wrap:nowrap!important;align-items:center!important;gap:5px!important;margin-left:auto!important}
html body #lesson .lesson-btns button{flex:0 1 auto!important;width:auto!important;min-width:0!important;height:34px!important;min-height:34px!important;padding:0 14px!important;margin:0!important;box-sizing:border-box!important;border-width:1px!important;border-radius:999px!important;font-size:14px!important;font-weight:700!important;line-height:1!important;white-space:nowrap!important}
html body #lesson #lessonMark{order:3!important;flex:0 0 auto!important}
html body #lesson #lessonMsg{order:4!important;flex:1 1 auto!important;text-align:right!important}
html body #lesson #lessonMark:empty,html body #lesson #lessonMsg:empty{display:none!important}
html body #video .vid-btns .vid-btn:not(.is-on),html body #video a.drive-in-ph .vid-btn,html body #lesson .lesson-btns button:not(.is-on):not(.is-done){background:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 7%,#fff))!important;border:1px solid var(--ub)!important;color:var(--navy)!important;font-weight:700!important;box-shadow:none!important}
html body #video .vid-btns .vid-btn.is-on,html body #lesson .lesson-btns button.is-on,html body #lesson .lesson-btns button.is-done{background:linear-gradient(135deg,color-mix(in srgb,var(--accent,#7c5cbf) 72%,#333876),var(--accent,#7c5cbf))!important;border:1px solid color-mix(in srgb,var(--accent,#7c5cbf) 72%,#333876)!important;color:#fff!important;font-weight:800!important;box-shadow:inset 0 -3px 0 color-mix(in srgb,var(--accent,#7c5cbf) 55%,#333876),0 3px 10px rgba(85,101,124,.18)!important}
/* 單元1開關式：中文翻譯/編輯課文用開關（開=顯示中文/編輯中），還原預設維持按鈕 */
html body #lesson .lesson-btns button.u1-switch{display:inline-flex!important;align-items:center!important;gap:6px!important;padding:0 14px!important}
html body #lesson .u1-sw-track{flex:0 0 auto!important;width:36px!important;height:20px!important;border-radius:999px!important;background:linear-gradient(135deg,#ddd6ef,#cfc6e8)!important;position:relative!important;transition:background .18s!important;box-shadow:inset 0 1px 3px rgba(51,56,118,.22)!important}
html body #lesson .u1-sw-knob{position:absolute!important;top:2px!important;left:2px!important;width:16px!important;height:16px!important;border-radius:50%!important;background:#fff!important;box-shadow:0 1px 4px rgba(51,56,118,.35)!important;transition:transform .18s!important}
html body #lesson button.u1-switch[aria-checked="true"] .u1-sw-track{background:linear-gradient(135deg,color-mix(in srgb,var(--accent,#7c5cbf) 72%,#333876),var(--accent,#7c5cbf))!important}
html body #lesson button.u1-switch[aria-checked="true"] .u1-sw-knob{transform:translateX(16px)!important}
html body #lesson .u1-sw-state{font-weight:700!important;color:var(--navy)!important}
html body #lesson button.u1-switch[aria-checked="false"] .u1-sw-state{color:#8a90a8!important}
/* 單元1詞彙：編輯詞彙/還原預設與「手語詞彙」標題同一橫列（訊息/已修改標記落到第二列） */
html body #vocab .vocab-head{display:flex!important;flex-wrap:wrap!important;align-items:center!important;gap:6px 8px!important;margin-bottom:10px!important}
html body #vocab .vocab-head .sec-head{flex:0 0 auto!important;margin:0!important}
html body #vocab .vocab-head .sec-head h2{margin:0!important;line-height:1.15!important;white-space:nowrap!important}
html body #vocab .vocab-btns{flex:0 1 auto!important;display:flex!important;flex-wrap:nowrap!important;align-items:center!important;gap:5px!important;margin-left:auto!important}
html body #vocab .vocab-btns button{flex:0 1 auto!important;width:auto!important;min-width:0!important;height:34px!important;min-height:34px!important;padding:0 14px!important;margin:0!important;font-size:14px!important;line-height:1!important;white-space:nowrap!important}
html body #vocab #vocabMark{order:3!important;flex:0 0 auto!important}
html body #vocab #vocabMsg{order:4!important;flex:1 1 auto!important;text-align:right!important}
html body #vocab #vocabMark:empty,html body #vocab #vocabMsg:empty{display:none!important}
html body.proj-big #lesson .lesson-head{flex-wrap:wrap!important}
html body.proj-big #lesson .lesson-btns button{height:34px!important;min-height:34px!important;padding:0 14px!important;font-size:14px!important}
html body.proj-big #vocab .vocab-head{flex-wrap:wrap!important}
html body.proj-big #vocab .vocab-btns button{height:34px!important;min-height:34px!important;padding:0 14px!important;font-size:14px!important}
@media(max-width:640px){
html body #video .vid-btns .vid-btn,html body #video a.drive-in-ph .vid-btn{height:32px!important;min-height:32px!important;padding:0 11px!important;font-size:13.5px!important}
html body #lesson .lesson-btns button,html body.proj-big #lesson .lesson-btns button{height:32px!important;min-height:32px!important;padding:0 11px!important;font-size:13.5px!important}
html body #lesson .lesson-btns button.u1-switch{gap:5px!important;padding:0 11px!important}
html body #lesson .u1-sw-track{width:32px!important;height:18px!important}
html body #lesson .u1-sw-knob{width:14px!important;height:14px!important}
html body #lesson button.u1-switch[aria-checked="true"] .u1-sw-knob{transform:translateX(14px)!important}
html body #vocab .vocab-btns button,html body.proj-big #vocab .vocab-btns button{height:32px!important;min-height:32px!important;padding:0 11px!important;font-size:13.5px!important}
}
@media(max-width:380px){
html body #video .vid-btns .vid-btn,html body #video a.drive-in-ph .vid-btn{padding:0 9px!important;font-size:12.5px!important}
html body #lesson .lesson-head{gap:6px!important}
html body #lesson .lesson-head .sec-head h2{font-size:24px!important}
html body #lesson .lesson-btns{gap:4px!important}
html body #lesson .lesson-btns button,html body.proj-big #lesson .lesson-btns button{height:32px!important;min-height:32px!important;padding:0 9px!important;font-size:12.5px!important}
html body #lesson .lesson-btns button.u1-switch{gap:4px!important;padding:0 9px!important}
html body #lesson .u1-sw-track{width:28px!important;height:16px!important}
html body #lesson .u1-sw-knob{width:12px!important;height:12px!important}
html body #lesson button.u1-switch[aria-checked="true"] .u1-sw-knob{transform:translateX(12px)!important}
html body #vocab .vocab-head{gap:6px!important}
html body #vocab .vocab-head .sec-head h2{font-size:24px!important}
html body #vocab .vocab-btns{gap:4px!important}
html body #vocab .vocab-btns button,html body.proj-big #vocab .vocab-btns button{padding:0 9px!important;font-size:12.5px!important}
}
@media(max-width:340px){
html body #lesson .lesson-head .sec-head h2{font-size:22px!important}
html body #lesson .lesson-btns button,html body.proj-big #lesson .lesson-btns button{height:32px!important;min-height:32px!important;padding:0 9px!important;font-size:12.5px!important}
html body #lesson .lesson-btns button.u1-switch{gap:4px!important;padding:0 9px!important}
html body #vocab .vocab-head .sec-head h2{font-size:22px!important}
html body #vocab .vocab-btns button,html body.proj-big #vocab .vocab-btns button{padding:0 9px!important;font-size:12.5px!important}
}
"""

# 單元1課文開關式＋影片按鈕選中狀態（只注入單元1）：包裝既有函式同步開關/aria-checked；
# 注意：初始 renderLesson() 在 let zhHidden 初始化之前執行，直接讀 zhHidden 會 TDZ 錯誤
# 並中斷整個 script（隱藏/顯示中文因此失效）；同步函式必須 try/catch，script 跑完再補同步一次。
UNIT1_STATE_JS = r"""
/* 單元1開關式：中文開=顯示、關=隱藏；編輯開=編輯中；還原/影片維持填滿選中 */
function unit1SwitchHtml(label,state){
 return '<span class="u1-sw-lab">'+label+'</span><span class="u1-sw-track" aria-hidden="true"><span class="u1-sw-knob"></span></span><span class="u1-sw-state">'+state+'</span>';}
function unit1LessonState(){
 try{
 const hb=document.querySelector("#hideBtn"),eb=document.querySelector("#lessonEditBtn");
 if(hb){const show=!zhHidden;
  hb.classList.remove("is-on");hb.setAttribute("role","switch");
  hb.setAttribute("aria-checked",show?"true":"false");
  hb.setAttribute("aria-label","中文翻譯顯示開關，目前"+(show?"顯示":"隱藏"));
  hb.innerHTML=unit1SwitchHtml("中文",show?"顯示":"隱藏");}
 if(eb){eb.classList.remove("is-on");eb.setAttribute("role","switch");
  eb.setAttribute("aria-checked",lessonEditing?"true":"false");
  eb.setAttribute("aria-label","編輯課文開關，目前"+(lessonEditing?"編輯中":"未編輯"));
  eb.innerHTML=unit1SwitchHtml("編輯",lessonEditing?"開":"關");}
 }catch(_){/* zhHidden 尚未初始化（初始 renderLesson）：保留靜態開關，稍後補同步 */}}
setTimeout(unit1LessonState,0);
const _u1RenderLesson=renderLesson;
renderLesson=function(){_u1RenderLesson();unit1LessonState();};
const _u1ToggleZh=toggleZh;
toggleZh=function(){_u1ToggleZh();unit1LessonState();};
let _u1ResetTimer=null;
const _u1ResetLesson=resetLesson;
resetLesson=function(){if(_u1ResetLesson()===false)return;/* 取消還原：不顯示✓已還原 */
 const rb=document.querySelector("#lessonResetBtn");if(!rb)return;
 rb.classList.add("is-done");rb.textContent="✓ 已還原";
 clearTimeout(_u1ResetTimer);
 _u1ResetTimer=setTimeout(()=>{rb.classList.remove("is-done");rb.textContent="還原預設";},1600);};
const _u1OpenVidPop=openVidPop;
openVidPop=function(mode){_u1OpenVidPop(mode);
 document.querySelectorAll("#video .vid-btns .vid-btn").forEach((b,i)=>{
  const on=(mode==="lesson"&&i===0)||(mode==="start"&&i===1);
  b.classList.toggle("is-on",on);b.setAttribute("aria-pressed",on?"true":"false");});};
/* 單元1例句消失修復：showVocab 先 renderExample 才把編輯開關放進彈窗，
   圖片載入完成後再補 renderExample 一次，確保例句文字與開關狀態都同步；
   編輯中或已換詞/關閉彈窗時不重繪，避免蓋掉正在編輯的內容。 */
const _u1ShowVocab=showVocab;
showVocab=async function(w,src){await _u1ShowVocab(w,src);
 try{const p=document.querySelector("#pop");
  if(p&&p.style.display==="grid"&&popWord===w&&!exEditing)renderExample(w);}catch(_){}};
"""

# 單元3格式鎖定（2026-12-26 使用者：第三單元格式沒統一）：線上版與本機雜湊相同、
# 結構與單元1一致，疑手機快取舊版；只對單元3重申單元1格式並更新檔案促使重載。
UNIT3_FORMAT_CSS = r"""
/* unit3 format unified with unit1 */
html body .hero-wrap{max-width:880px!important;margin:12px auto 0!important;padding:0 14px!important;box-sizing:border-box!important}
html body .hero{border-radius:18px!important;overflow:hidden!important}
html body .hero img{display:block!important;width:100%!important;height:auto!important;aspect-ratio:1100/523!important;object-fit:cover!important;object-position:center!important}
html body .hero-card{margin:12px 0 0!important;padding:20px 22px 18px!important;border-radius:22px!important;text-align:left!important;box-sizing:border-box!important}
html body .hero-card .room-badge{margin:0 0 10px!important;display:inline-flex!important;align-items:center!important}
html body .hero-card h1{font-size:clamp(26px,6vw,38px)!important;line-height:1.35!important;margin:0 0 6px!important}
html body .hero-card h1 .h1-unit{display:block!important;font-size:15px!important;font-weight:700!important;letter-spacing:.22em!important;margin:0 0 3px!important}
html body .hero-card .sub{font-size:15px!important;line-height:1.75!important;margin:0!important}
html body .hero-meta{display:flex!important;flex-wrap:wrap!important;gap:8px!important;margin-top:14px!important;align-items:stretch!important}
html body .hero-meta span{display:inline-flex!important;align-items:center!important;justify-content:center!important;text-align:center!important;flex:1 1 auto!important;min-height:34px!important;padding:5px 14px!important;font-size:13px!important;line-height:1.35!important;border-radius:999px!important;box-sizing:border-box!important}
html body nav{display:flex!important;flex-wrap:nowrap!important;overflow-x:auto!important;overflow-y:hidden!important;gap:6px!important;align-items:center!important;scrollbar-width:none!important}
html body nav a,html body nav button.proj-btn{display:inline-flex!important;align-items:center!important;justify-content:center!important;flex:0 0 auto!important;height:36px!important;min-height:36px!important;padding:0 13px!important;margin:0!important;box-sizing:border-box!important;border-radius:999px!important;font-size:14px!important;white-space:nowrap!important}
html body #video .vph{flex-direction:column!important;gap:12px!important}
html body #video .vid-btns{display:flex!important;flex-wrap:wrap!important;gap:6px!important;margin-top:8px!important}
html body #video a.drive-in-ph{text-decoration:none!important}
@media(max-width:640px){
html body .hero-card{padding:17px 16px 15px!important;border-radius:20px!important}
html body .hero-card .room-badge{margin-bottom:9px!important}
html body .hero-card h1{font-size:27px!important;line-height:1.3!important;margin:0 0 5px!important}
html body .hero-card .sub{font-size:14.5px!important;line-height:1.7!important}
html body .hero-meta{display:grid!important;grid-template-columns:1fr 1fr!important;gap:8px!important}
html body .hero-meta span{min-height:36px!important;padding:5px 6px!important}
html body .hero-meta span:last-child{grid-column:1/-1!important}
html body nav a,html body nav button.proj-btn{height:34px!important;min-height:34px!important;padding:0 11px!important;font-size:13.5px!important}
}
"""

# 全單元刪標籤後，教室徽章改放標題卡最上方
UNIT_BADGE_JS = r"""
/* 單元1：無 hero-tag，教室徽章放進標題卡最上方 */
showRoomBadge=function(){if(!ROOM||document.querySelector("[data-room-pick]"))return;
 const b=document.createElement("span");b.className="room-badge";b.id="roomBadge";
 const t=roomLabel(ROOM)+"（本教室獨立保存）";b.textContent=t;b.title=t;
 const card=document.querySelector(".hero-card");
 if(card)card.insertBefore(b,card.firstChild);
 else if(document.body)document.body.insertBefore(b,document.body.firstChild);};
"""

# 全單元（含綜合任務）編輯開關式（2026-12-27 使用者：所有單元出現「編輯」的部分改開關式）：
# 開=編輯中（軌道深色、滑鈕右）、關=未編輯；還原/保存等瞬間動作維持按鈕。
# 窄列（句型四鈕、本題、例句彈窗）標籤縮為「編輯」，aria-label 保留完整名稱。
EDIT_SWITCH_CSS = r"""
button.edit-switch{display:inline-flex!important;align-items:center!important;gap:6px!important;white-space:nowrap!important}
button.edit-switch .es-track{flex:0 0 auto!important;width:36px!important;height:20px!important;border-radius:999px!important;background:linear-gradient(135deg,#ddd6ef,#cfc6e8)!important;position:relative!important;transition:background .18s!important;box-shadow:inset 0 1px 3px rgba(51,56,118,.22)!important}
button.edit-switch .es-knob{position:absolute!important;top:2px!important;left:2px!important;width:16px!important;height:16px!important;border-radius:50%!important;background:#fff!important;box-shadow:0 1px 4px rgba(51,56,118,.35)!important;transition:transform .18s!important}
button.edit-switch[aria-checked="true"] .es-track{background:linear-gradient(135deg,color-mix(in srgb,var(--accent,#7c5cbf) 72%,#333876),var(--accent,#7c5cbf))!important}
button.edit-switch[aria-checked="true"] .es-knob{transform:translateX(16px)!important}
button.edit-switch .es-state{font-weight:800!important;color:var(--navy,#333876)!important}
button.edit-switch[aria-checked="false"] .es-state{color:#8a90a8!important}
@media(max-width:640px){
button.edit-switch{gap:5px!important}
button.edit-switch .es-track{width:32px!important;height:18px!important}
button.edit-switch .es-knob{width:14px!important;height:14px!important}
button.edit-switch[aria-checked="true"] .es-knob{transform:translateX(14px)!important}
#act .patbtns button.edit-switch,#act .qtools button.edit-switch,#pop .exhead button.edit-switch{gap:4px!important;padding:0 6px!important}
#act .patbtns button.edit-switch .es-track,#act .qtools button.edit-switch .es-track,#pop .exhead button.edit-switch .es-track{width:28px!important;height:16px!important}
#act .patbtns button.edit-switch .es-knob,#act .qtools button.edit-switch .es-knob,#pop .exhead button.edit-switch .es-knob{width:12px!important;height:12px!important}
#act .patbtns button.edit-switch[aria-checked="true"] .es-knob,#act .qtools button.edit-switch[aria-checked="true"] .es-knob,#pop .exhead button.edit-switch[aria-checked="true"] .es-knob{transform:translateX(12px)!important}
}
@media(max-width:380px){
button.edit-switch .es-track{width:28px!important;height:16px!important}
button.edit-switch .es-knob{width:12px!important;height:12px!important}
button.edit-switch[aria-checked="true"] .es-knob{transform:translateX(12px)!important}
}
"""
EDIT_SWITCH_JS = r"""
/* 編輯開關式：開=編輯中、關=未編輯（setEditSwitch 同步滑鈕/文字/aria-checked） */
function editSwitchHtml(label,on){
 return '<span class="es-lab">'+label+'</span><span class="es-track" aria-hidden="true"><span class="es-knob"></span></span><span class="es-state">'+(on?"開":"關")+'</span>';}
function setEditSwitch(btn,label,on,aria){if(!btn)return;
 btn.classList.add("edit-switch");btn.setAttribute("role","switch");
 btn.setAttribute("aria-checked",on?"true":"false");
 btn.setAttribute("aria-label",(aria||label)+"開關，目前"+(on?"編輯中":"未編輯"));
 btn.innerHTML=editSwitchHtml(label,on);}
/* 還原預設確認保護：按下先確認，取消＝完全不動（不改畫面、不存雲端、編輯開關不跳）；確定才執行原還原邏輯 */
function confirmRestore(label){return confirm("確定要還原預設"+(label||"")+"嗎？\n\n這會清除老師自己改的內容，回到預設，無法復原。\n按「取消」不會有任何改變。");}
"""


# 全單元按鍵框與字體比照單元1影片按鈕（2026-12-27 使用者指定；同日全冊稽核）：
# 桌機 34px/14px/padding 0 14px，手機 32px/13.5px/0 11px，≤380px 32px/12.5px/0 9px。
# 投影大字只放大學習內容，控制按鈕維持完全相同尺寸，避免同一列大小不一。
# 內容型元素不縮小：語序詞卡 .tok、綜合任務地圖卡 .station-btn、文化題卡 .qs-card-btn、
# 文化標題列 .culture-explain-toggle。關閉/刪除圖示框同高同寬，圖示字級保留可辨識大小。
# 四等分句型列與題號圓鈕保留較小左右 padding，避免手機裁切；高度與字體仍完全相同。
BUTTON_MATCH_CSS = r"""
html body button:not(.tok):not(.station-btn):not(.qs-card-btn):not(.culture-explain-toggle),
html body nav a,html body .imgbtn,html body .hero-meta span,html body .ordmeta .score,html body #qTitle,
html body .portal-back,html body select,
html body .unit-topbar>a,html body .topbar>a,html body a.drive-in-ph,html body .deck-meta .count,
html body #video .vid-btns .vid-btn,html body #video a.drive-in-ph .vid-btn,
html body #lesson .lesson-btns button,html body #vocab .vocab-btns button,
html body.proj-big #video .vid-btns .vid-btn,html body.proj-big #video a.drive-in-ph .vid-btn,
html body.proj-big #lesson .lesson-btns button,html body.proj-big #vocab .vocab-btns button,
html body.mission nav.pill a,html body.mission nav.pill button.proj-btn,
html body.mission.proj-big nav.pill a,html body.mission.proj-big nav.pill button.proj-btn{
height:34px!important;min-height:34px!important;padding:0 14px!important;box-sizing:border-box!important;
border-width:1px!important;border-radius:999px!important;font-size:14px!important;font-weight:700!important;line-height:1!important;white-space:nowrap!important}
html body .unit-topbar>a,html body .topbar>a,html body .unit-topbar .unit-bgbtn,html body .topbar .bgbtn,html body a.drive-in-ph{display:inline-flex!important;align-items:center!important;justify-content:center!important;text-decoration:none!important}
html body input:not([type="checkbox"]):not([type="radio"]):not([type="file"]),html body textarea{font-size:16px!important}
html body .unit-bgmenu .mopt,html body .bgmenu .mopt{display:flex!important;align-items:center!important;height:34px!important;min-height:34px!important;padding:0 10px!important;box-sizing:border-box!important;border-width:1px!important;font-size:14px!important;line-height:1!important;white-space:nowrap!important}
html body .room-name-btn[hidden]{display:none!important}
html body a.drive-in-ph{padding:0!important;border:0!important}
html body nav a.tab-on,html body nav button.proj-btn.on,html body button.primary,html body button.sel,
html body .chips button.sel,html body .opt.sel,html body .card-chip.current,
html body #slotPop .popsecs button.sel,html body .actpop-start,html body .slotpop-ansbtn,
html body #video .vid-btns .vid-btn.is-on,html body #lesson .lesson-btns button.is-on,
html body #lesson .lesson-btns button.is-done,html body button.edit-switch .es-state,
html body #lesson .u1-sw-state{font-weight:700!important}
html body button.x,html body button.icon-btn{width:34px!important;min-width:34px!important;padding:0!important;font-size:18px!important}
html body button[title="刪除這一句"],html body button[title="刪除這個詞"],html body button[title="刪除這個選項"]{width:34px!important;min-width:34px!important;padding:0!important}
html body button.x{border-radius:50%!important}
html body button.icon-btn{border-radius:10px!important}
html body #act .patbtns button{padding:0 3px!important}
html body .qnav .qnum{flex:0 0 34px!important;width:34px!important;padding:0!important;border-radius:50%!important}
@media(max-width:640px){
html body button:not(.tok):not(.station-btn):not(.qs-card-btn):not(.culture-explain-toggle),
html body nav a,html body .imgbtn,html body .hero-meta span,html body .ordmeta .score,html body #qTitle,
html body .portal-back,html body select,
html body .unit-topbar>a,html body .topbar>a,html body a.drive-in-ph,html body .deck-meta .count,
html body #video .vid-btns .vid-btn,html body #video a.drive-in-ph .vid-btn,
html body #lesson .lesson-btns button,html body #vocab .vocab-btns button,
html body.proj-big #video .vid-btns .vid-btn,html body.proj-big #video a.drive-in-ph .vid-btn,
html body.proj-big #lesson .lesson-btns button,html body.proj-big #vocab .vocab-btns button,
html body.mission nav.pill a,html body.mission nav.pill button.proj-btn,
html body.mission.proj-big nav.pill a,html body.mission.proj-big nav.pill button.proj-btn{
height:32px!important;min-height:32px!important;padding:0 11px!important;font-size:13.5px!important}
html body button.x,html body button.icon-btn{width:32px!important;min-width:32px!important;padding:0!important;font-size:17px!important}
html body button[title="刪除這一句"],html body button[title="刪除這個詞"],html body button[title="刪除這個選項"]{width:32px!important;min-width:32px!important;padding:0!important}
html body .unit-bgmenu .mopt,html body .bgmenu .mopt{height:32px!important;min-height:32px!important;font-size:13.5px!important}
html body #act .patbtns button{padding:0 3px!important}
html body .qnav .qnum{flex-basis:32px!important;width:32px!important;padding:0!important}
}
@media(max-width:380px){
html body button:not(.tok):not(.station-btn):not(.qs-card-btn):not(.culture-explain-toggle),
html body nav a,html body .imgbtn,html body .hero-meta span,html body .ordmeta .score,html body #qTitle,
html body .portal-back,html body select,
html body .unit-topbar>a,html body .topbar>a,html body a.drive-in-ph,html body .deck-meta .count,
html body #video .vid-btns .vid-btn,html body #video a.drive-in-ph .vid-btn,
html body #lesson .lesson-btns button,html body #vocab .vocab-btns button,
html body.proj-big #video .vid-btns .vid-btn,html body.proj-big #video a.drive-in-ph .vid-btn,
html body.proj-big #lesson .lesson-btns button,html body.proj-big #vocab .vocab-btns button,
html body.mission nav.pill a,html body.mission nav.pill button.proj-btn,
html body.mission.proj-big nav.pill a,html body.mission.proj-big nav.pill button.proj-btn{
padding:0 9px!important;font-size:12.5px!important}
html body button.x,html body button.icon-btn{padding:0!important;font-size:16px!important}
html body #act .patbtns button{padding:0 3px!important}
html body .qnav .qnum{padding:0!important}
html body .unit-bgmenu .mopt,html body .bgmenu .mopt{padding:0 8px!important;font-size:12.5px!important}
}
"""

# 單元1句型列（2026-12-27 使用者截圖：編輯開關被裁切，只套單元1）：
# 原四等分欄位在使用者手機（內容寬約292px）每欄約68px，編輯開關內容約83px被擠裁。
# 改依內容比例分配欄寬（句型:句型:編輯:還原 = .82:.82:1.32:1.02），框與文字距離自動均勻；
# 字體/框高維持全冊統一（桌機34px/14px、手機32px/13.5px、≤380px 32px/12.5px），
# 開關軌道比照課文開關（桌機36px、手機32px、≤380px 28px），投影大字不放大。
UNIT1_PATTERN_CSS = r"""
html body #act .patbtns,html body.proj-big #act .patbtns{display:flex!important;flex-wrap:nowrap!important;overflow-x:auto!important;overflow-y:hidden!important;scrollbar-width:none!important;gap:6px!important;align-items:center!important;padding-bottom:2px!important}
html body #act .patbtns::-webkit-scrollbar{display:none!important}
html body #act .patbtns button,html body.proj-big #act .patbtns button{display:inline-flex!important;align-items:center!important;justify-content:center!important;flex:0 0 auto!important;width:auto!important;min-width:0!important;height:34px!important;min-height:34px!important;margin:0!important;padding:0 12px!important;box-sizing:border-box!important;border-width:1px!important;border-radius:999px!important;font-size:14px!important;font-weight:700!important;line-height:1!important;white-space:nowrap!important;overflow:hidden!important}
html body #act .patbtns button.edit-switch{gap:6px!important}
html body #act .patbtns button.edit-switch .es-lab,html body #act .patbtns button.edit-switch .es-state{flex:0 0 auto!important}
html body #act .patbtns button.edit-switch .es-track{flex:0 0 auto!important;width:36px!important;height:20px!important}
html body #act .patbtns button.edit-switch .es-knob{width:16px!important;height:16px!important}
html body #act .patbtns button.edit-switch[aria-checked="true"] .es-knob{transform:translateX(16px)!important}
@media(max-width:640px){
html body #act .patbtns,html body.proj-big #act .patbtns{gap:5px!important}
html body #act .patbtns button,html body.proj-big #act .patbtns button{height:32px!important;min-height:32px!important;padding:0 11px!important;font-size:13.5px!important}
html body #act .patbtns button.edit-switch{gap:4px!important}
html body #act .patbtns button.edit-switch .es-track{width:32px!important;height:18px!important}
html body #act .patbtns button.edit-switch .es-knob{width:14px!important;height:14px!important}
html body #act .patbtns button.edit-switch[aria-checked="true"] .es-knob{transform:translateX(14px)!important}
}
@media(max-width:380px){
html body #act .patbtns,html body.proj-big #act .patbtns{gap:4px!important}
html body #act .patbtns button,html body.proj-big #act .patbtns button{height:32px!important;min-height:32px!important;padding:0 9px!important;font-size:12.5px!important}
html body #act .patbtns button.edit-switch{gap:3px!important}
html body #act .patbtns button.edit-switch .es-track{width:28px!important;height:16px!important}
html body #act .patbtns button.edit-switch .es-knob{width:12px!important;height:12px!important}
html body #act .patbtns button.edit-switch[aria-checked="true"] .es-knob{transform:translateX(12px)!important}
}
"""

# 單元1課文排版比照綜合活動練習題（2026-12-27 使用者：第一張練習題文字舒服，
# 課文色框壓迫感重；只套單元1）：手語改純文字以全形／分隔、不再用詞彙色框，
# 字級/行高/中文小字與 #act .qa .q 完全相同（手語 clamp(23px,5.2vw,31px)/1.45/800，
# 中文16px/1.5/600），投影大字時課文列維持同尺寸（練習題亦因 ID 權重不放大）。
# 詞彙仍可點看圖片例句（透明 span，無框）；句子/影片彈窗同步純文字／分隔，
# 但保留彈窗放大字級。儲存資料不變，只改顯示。
UNIT1_LESSON_FONT_CSS = r"""
html body #lesson .sent{padding:14px 15px!important;border-radius:15px!important}
html body #lesson .sent .g,html body.proj-big #lesson .sent .g{
display:block!important;white-space:pre-wrap!important;overflow-wrap:anywhere!important;
font-size:clamp(23px,5.2vw,31px)!important;font-weight:800!important;line-height:1.45!important}
html body #lesson .sent .z,html body.proj-big #lesson .sent .z{
font-size:16px!important;font-weight:600!important;line-height:1.5!important;margin-top:3px!important}
/* 單元1對話劇本字級比照課文（2026-12-27 使用者指定，只套單元1）：
   語序 clamp(23px,5.2vw,31px)/800/1.45、中文16px/600/1.5，投影大字維持同尺寸；
   編輯劇本的語序/中文輸入框同步同字級。 */
html body #task #scriptBox .line .g,html body.proj-big #task #scriptBox .line .g,
html body #task #scriptBox .line input[data-line$=":g"],html body.proj-big #task #scriptBox .line input[data-line$=":g"]{
font-size:clamp(23px,5.2vw,31px)!important;font-weight:800!important;line-height:1.45!important}
html body #task #scriptBox .line .z,html body.proj-big #task #scriptBox .line .z,
html body #task #scriptBox .line input[data-line$=":z"],html body.proj-big #task #scriptBox .line input[data-line$=":z"]{
font-size:16px!important;font-weight:600!important;line-height:1.5!important}
html body #task #scriptBox .line .z,html body.proj-big #task #scriptBox .line .z{margin-top:3px!important}
html body #lesson .sent .g .tok,html body #sentPop .g .tok,html body #vidPop .g .tok{
display:inline!important;background:transparent!important;border:0!important;border-radius:0!important;
padding:0!important;margin:0!important;box-shadow:none!important;font-size:inherit!important;letter-spacing:normal!important;
white-space:normal!important;word-break:normal!important;overflow-wrap:anywhere!important}
html body #lesson .sent .g .tok:hover,html body #lesson .sent .g .tok:active,
html body #sentPop .g .tok:hover,html body #sentPop .g .tok:active,
html body #vidPop .g .tok:hover,html body #vidPop .g .tok:active{
background:transparent!important;box-shadow:inset 0 -2px 0 var(--accent,#7c5cbf)!important}
html body #sentPop .g,html body #vidPop .g{display:block!important;white-space:pre-wrap!important;overflow-wrap:anywhere!important;font-weight:800!important}
html body #sentPop .g{font-size:clamp(30px,5.2vw,44px)!important}
html body.proj-big #sentPop .g{font-size:clamp(38px,6vw,56px)!important}
/* 課文彈窗中文翻譯縮小（2026-12-27 使用者紅框：語序才是重點，只套單元1）：
   原桌機 clamp(20px,3vw,26px)、手機20px、投影大字30px，與語序太接近；
   改桌機17px、投影19px、手機一律16px（與課文列中文同級），語序字級不變。 */
html body #sentPop .z{font-size:17px!important;font-weight:600!important;line-height:1.55!important;margin-top:10px!important}
html body.proj-big #sentPop .z{font-size:19px!important}
html body #vidPop .g{font-size:clamp(24px,4vw,34px)!important}
html body.proj-big #vidPop .g{font-size:clamp(30px,4.6vw,42px)!important}
@media(max-width:640px){html body #sentPop .g,html body.proj-big #sentPop .g{font-size:30px!important}
html body #sentPop .z,html body.proj-big #sentPop .z{font-size:16px!important}
html body #vidPop .g,html body.proj-big #vidPop .g{font-size:23px!important}}
html body #lesson .sent .g .pause,html body #sentPop .g .pause,html body #vidPop .g .pause{display:inline-block!important}
"""

# 單元1詞彙彈窗（2026-12-27 使用者紅框指定，只套單元1）：例句「編輯」開關與
# 「還原預設」移到與「更換圖片」同一橫列（由 popTools() 同列產生，例句列只留
# 「例句」標籤）；三顆同高同字級比照全冊統一按鈕（桌機34px/14px、手機32px/
# 13.5px、≤380px 32px/12.5px），不換行、不裁切；上傳訊息空時不佔位，
# 有訊息時在同列縮小省略，不把按鈕擠出列外。投影大字不放大控制鈕。
# 例句消失修復（2026-12-27 使用者截圖：例句框只剩標籤）：全冊彈窗 CSS 以
# :has(.exedit:not([style*="display: none"])) 隱藏例句，但編輯框初始 style 是
# "display:none"（無空格），renderExample 未跑到正規化那行時例句就被藏住。
# 單元1改為只有編輯框真的打開（display: block）才隱藏例句，其餘一律顯示。
UNIT1_POP_CSS = r"""
html body #pop .box .ex>.g,html body #pop .box .ex>.z{display:block!important}
html body #pop .box .ex:has(.exedit[style*="display: block"])>.g,html body #pop .box .ex:has(.exedit[style*="display: block"])>.z{display:none!important}
html body #pop .box .imgtools,html body.proj-big #pop .box .imgtools{display:flex!important;flex-wrap:nowrap!important;align-items:center!important;justify-content:center!important;gap:6px!important;margin-top:6px!important;min-height:34px!important}
html body #pop .box .imgtools .imgbtn,html body #pop .box .imgtools button,
html body.proj-big #pop .box .imgtools .imgbtn,html body.proj-big #pop .box .imgtools button{
display:inline-flex!important;align-items:center!important;justify-content:center!important;flex:0 0 auto!important;
width:auto!important;min-width:0!important;height:34px!important;min-height:34px!important;margin:0!important;
padding:0 14px!important;box-sizing:border-box!important;border-width:1px!important;border-radius:999px!important;
font-size:14px!important;font-weight:700!important;line-height:1!important;white-space:nowrap!important}
html body #pop .box .imgtools button{background:linear-gradient(135deg,rgba(255,255,255,.85),color-mix(in srgb,var(--accent,#7c5cbf) 7%,#fff))!important;border:1px solid var(--ub)!important;color:var(--slate)!important;box-shadow:none!important}
html body #pop .box .imgtools button.edit-switch{gap:6px!important}
html body #pop .box .imgtools button.edit-switch .es-lab,html body #pop .box .imgtools button.edit-switch .es-state{flex:0 0 auto!important}
html body #pop .box .imgtools button.edit-switch .es-track{flex:0 0 auto!important;width:36px!important;height:20px!important}
html body #pop .box .imgtools button.edit-switch .es-knob{width:16px!important;height:16px!important}
html body #pop .box .imgtools button.edit-switch[aria-checked="true"] .es-knob{transform:translateX(16px)!important}
html body #pop .box .imgtools #popImgMsg{flex:0 1 auto!important;min-width:0!important;white-space:nowrap!important;overflow:hidden!important;text-overflow:ellipsis!important}
html body #pop .box .imgtools #popImgMsg:empty{display:none!important}
@media(max-width:640px){
html body #pop .box .imgtools,html body.proj-big #pop .box .imgtools{gap:5px!important;min-height:32px!important}
html body #pop .box .imgtools .imgbtn,html body #pop .box .imgtools button,
html body.proj-big #pop .box .imgtools .imgbtn,html body.proj-big #pop .box .imgtools button{
height:32px!important;min-height:32px!important;padding:0 11px!important;font-size:13.5px!important}
html body #pop .box .imgtools button.edit-switch{gap:5px!important}
html body #pop .box .imgtools button.edit-switch .es-track{width:32px!important;height:18px!important}
html body #pop .box .imgtools button.edit-switch .es-knob{width:14px!important;height:14px!important}
html body #pop .box .imgtools button.edit-switch[aria-checked="true"] .es-knob{transform:translateX(14px)!important}
}
@media(max-width:380px){
html body #pop .box .imgtools,html body.proj-big #pop .box .imgtools{gap:4px!important}
html body #pop .box .imgtools .imgbtn,html body #pop .box .imgtools button,
html body.proj-big #pop .box .imgtools .imgbtn,html body.proj-big #pop .box .imgtools button{
height:32px!important;min-height:32px!important;padding:0 9px!important;font-size:12.5px!important}
html body #pop .box .imgtools button.edit-switch{gap:4px!important}
html body #pop .box .imgtools button.edit-switch .es-track{width:28px!important;height:16px!important}
html body #pop .box .imgtools button.edit-switch .es-knob{width:12px!important;height:12px!important}
html body #pop .box .imgtools button.edit-switch[aria-checked="true"] .es-knob{transform:translateX(12px)!important}
}
"""
# 全冊彈窗語序/中文翻譯字級統一（2026-12-27 使用者指定）：第9冊所有含
# 手語語序＋中文翻譯句子的彈窗，字級比照單元1課文彈窗（使用者確認舒服）：
# 語序桌機 clamp(30px,5.2vw,44px)、投影大字 clamp(38px,6vw,56px)、
# 手機（≤640px，含投影大字）30px；中文桌機17px、投影19px、手機16px。
# 涵蓋：課文句子彈窗、影片彈窗、詞彙彈窗例句、綜合活動彈窗（句型例句＋
# 練習題問/答）、對話劇本彈窗（單元頁＋綜合任務）。只改字級，字重/行高/
# 顏色/版面與各彈窗原有結構不變；入口頁無此類彈窗，不套用。
POPUP_FONT_CSS = r"""
html body #sentPop .g,html body #sentPop .g .tok,
html body #vidPop .g,html body #vidPop .g .tok,
html body #dlgPop .g,
html body #pop .box .ex .g,
html body #slotPop .actpop-ex .g,
html body #slotPop .qa .q .g,html body #slotPop .qa .a .g{
font-size:clamp(30px,5.2vw,44px)!important}
html body.proj-big #sentPop .g,html body.proj-big #sentPop .g .tok,
html body.proj-big #vidPop .g,html body.proj-big #vidPop .g .tok,
html body.proj-big #dlgPop .g,
html body.proj-big #pop .box .ex .g,
html body.proj-big #slotPop .actpop-ex .g,
html body.proj-big #slotPop .qa .q .g,html body.proj-big #slotPop .qa .a .g{
font-size:clamp(38px,6vw,56px)!important}
html body #sentPop .z,html body #vidPop .z,html body #dlgPop .z,
html body #pop .box .ex .z,
html body #slotPop .actpop-ex .z,
html body #slotPop .qa .q .z,html body #slotPop .qa .a .z{
font-size:17px!important}
html body.proj-big #sentPop .z,html body.proj-big #vidPop .z,
html body.proj-big #dlgPop .z,
html body.proj-big #pop .box .ex .z,
html body.proj-big #slotPop .actpop-ex .z,
html body.proj-big #slotPop .qa .q .z,html body.proj-big #slotPop .qa .a .z{
font-size:19px!important}
@media(max-width:640px){
html body #sentPop .g,html body #sentPop .g .tok,
html body #vidPop .g,html body #vidPop .g .tok,
html body #dlgPop .g,
html body #pop .box .ex .g,
html body #slotPop .actpop-ex .g,
html body #slotPop .qa .q .g,html body #slotPop .qa .a .g,
html body.proj-big #sentPop .g,html body.proj-big #sentPop .g .tok,
html body.proj-big #vidPop .g,html body.proj-big #vidPop .g .tok,
html body.proj-big #dlgPop .g,
html body.proj-big #pop .box .ex .g,
html body.proj-big #slotPop .actpop-ex .g,
html body.proj-big #slotPop .qa .q .g,html body.proj-big #slotPop .qa .a .g{
font-size:30px!important}
html body #sentPop .z,html body #vidPop .z,html body #dlgPop .z,
html body #pop .box .ex .z,
html body #slotPop .actpop-ex .z,
html body #slotPop .qa .q .z,html body #slotPop .qa .a .z,
html body.proj-big #sentPop .z,html body.proj-big #vidPop .z,
html body.proj-big #dlgPop .z,
html body.proj-big #pop .box .ex .z,
html body.proj-big #slotPop .actpop-ex .z,
html body.proj-big #slotPop .qa .q .z,html body.proj-big #slotPop .qa .a .z{
font-size:16px!important}
}
"""
# 單元1任務卡選項整理（2026-12-27 使用者截圖：版面雜亂，只套單元1）：
# 原本九個類別各自一張大卡、投影大字把類別字放大到19px，選項起點不一。
# 改為同一張清爽卡片：左欄類別固定寬度對齊、右欄選項靠左排列換行，
# 類別字與選項按鈕完全比照影片按鈕（桌機34px/14px、手機32px/13.5px、
# ≤380px 32px/12.5px），投影大字不放大；類別間只留淡分隔線。
UNIT1_TASK_CSS = r"""
html body #task #cats,html body.proj-big #task #cats{
background:linear-gradient(150deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 6%,#fff))!important;
border:1px solid var(--ub)!important;border-radius:18px!important;
padding:4px 14px!important;margin:0 0 14px!important;box-shadow:0 4px 14px rgba(93,100,117,.07)!important}
html body #task #cats .cat,html body.proj-big #task #cats .cat{
position:relative!important;background:transparent!important;border:0!important;border-radius:0!important;
box-shadow:none!important;margin:0!important;padding:8px 0 8px 140px!important;
min-height:34px!important;box-sizing:border-box!important;font-size:14px!important;line-height:1!important}
html body #task #cats .cat+.cat,html body.proj-big #task #cats .cat+.cat{
border-top:1px solid color-mix(in srgb,var(--accent,#7c5cbf) 16%,#fff)!important}
html body #task #cats .cat>b,html body.proj-big #task #cats .cat>b{
position:absolute!important;left:0!important;top:50%!important;transform:translateY(-50%)!important;
width:128px!important;box-sizing:border-box!important;padding-right:8px!important;
font-size:14px!important;font-weight:700!important;line-height:1.35!important;color:var(--navy)!important}
html body #task #cats .cat button,html body.proj-big #task #cats .cat button{
display:inline-flex!important;align-items:center!important;justify-content:center!important;
height:34px!important;min-height:34px!important;margin:0 6px 6px 0!important;padding:0 14px!important;
box-sizing:border-box!important;border-width:1px!important;border-radius:999px!important;
font-size:14px!important;font-weight:700!important;line-height:1!important;white-space:nowrap!important;
vertical-align:top!important}
html body #task #cats .cat button:last-child{margin-right:0!important}
html body #task #cats .cat button.sel,html body.proj-big #task #cats .cat button.sel{
font-weight:700!important}
html body #task #cats .cat button.sel::before{content:"✓ "!important}
@media(max-width:640px){
html body #task #cats,html body.proj-big #task #cats{padding:2px 10px!important;border-radius:16px!important}
html body #task #cats .cat,html body.proj-big #task #cats .cat{
padding:7px 0 7px 100px!important;min-height:32px!important;font-size:13.5px!important}
html body #task #cats .cat>b,html body.proj-big #task #cats .cat>b{
width:92px!important;padding-right:6px!important;font-size:13.5px!important}
html body #task #cats .cat button,html body.proj-big #task #cats .cat button{
height:32px!important;min-height:32px!important;margin:0 5px 5px 0!important;
padding:0 11px!important;font-size:13.5px!important}
}
@media(max-width:380px){
html body #task #cats .cat,html body.proj-big #task #cats .cat{
padding-left:92px!important;font-size:12.5px!important}
html body #task #cats .cat>b,html body.proj-big #task #cats .cat>b{
width:84px!important;font-size:12.5px!important}
html body #task #cats .cat button,html body.proj-big #task #cats .cat button{
padding:0 9px!important;font-size:12.5px!important}
}
/* 單元1角色圖例（2026-12-27 使用者紅框：醜死了，只套單元1）：原本外層 .line
   卡片框＋內層 .role 膠囊雙層巢狀，左緣厚邊看起來被裁切。拆掉外層框，
   只留單層膠囊，尺寸比照影片按鈕（桌機34px/14px、手機32px/13.5px、
   ≤380px 32px/12.5px），投影大字不放大；角色深淺色沿用劇本列。 */
html body #task #roleLegend,html body.proj-big #task #roleLegend{
display:flex!important;flex-wrap:wrap!important;align-items:center!important;
gap:8px!important;margin:2px 0 12px!important;padding:0 2px!important;box-sizing:border-box!important}
html body #task #roleLegend .line,html body.proj-big #task #roleLegend .line{
display:inline-flex!important;align-items:center!important;background:transparent!important;
border:0!important;border-left:0!important;border-radius:0!important;box-shadow:none!important;
margin:0!important;padding:0!important;min-height:0!important}
html body #task #roleLegend .line .role,html body.proj-big #task #roleLegend .line .role{
display:inline-flex!important;align-items:center!important;justify-content:center!important;
height:34px!important;min-height:34px!important;min-width:56px!important;margin:0!important;
padding:0 14px!important;box-sizing:border-box!important;border-radius:999px!important;
font-size:14px!important;font-weight:700!important;line-height:1!important;white-space:nowrap!important}
@media(max-width:640px){
html body #task #roleLegend .line .role,html body.proj-big #task #roleLegend .line .role{
height:32px!important;min-height:32px!important;min-width:52px!important;
padding:0 11px!important;font-size:13.5px!important}
}
@media(max-width:380px){
html body #task #roleLegend .line .role,html body.proj-big #task #roleLegend .line .role{
padding:0 9px!important;font-size:12.5px!important}
}
"""
# 單元1語序詞卡（2026-12-27 使用者紅框/藍框，只套單元1）：
# 詞卡字體與題目中文句 #qZh 完全相同（一般20px、投影大字27px、粗體700）；
# 框依文字自動貼合（寬高 auto、內距收緊），不再一大塊空白。答案框內已排入
# 的詞卡與拖曳中的複本同步同尺寸，避免移動時跳大小。
UNIT1_ORDER_CSS = r"""
html body #order #tokBox,html body #order #ansBox{
display:flex!important;flex-wrap:wrap!important;align-items:center!important;
gap:8px!important;box-sizing:border-box!important}
html body #order #tokBox button.tok,html body #order #ansBox button.tok,
html body button.tok.dragghost{
display:inline-flex!important;align-items:center!important;justify-content:center!important;
flex:0 1 auto!important;width:auto!important;min-width:0!important;max-width:100%!important;
height:auto!important;min-height:0!important;margin:0!important;padding:6px 10px!important;
box-sizing:border-box!important;border-radius:12px!important;
font-size:20px!important;font-weight:700!important;line-height:1.25!important;
text-align:center!important;white-space:normal!important;overflow-wrap:break-word!important}
html body.proj-big #order #tokBox button.tok,html body.proj-big #order #ansBox button.tok,
html body.proj-big button.tok.dragghost{
padding:7px 11px!important;font-size:27px!important}
@media(max-width:640px){
html body #order #tokBox,html body #order #ansBox{gap:7px!important}
html body #order #tokBox button.tok,html body #order #ansBox button.tok,
html body button.tok.dragghost{padding:5px 9px!important;border-radius:11px!important}
html body.proj-big #order #tokBox button.tok,html body.proj-big #order #ansBox button.tok,
html body.proj-big button.tok.dragghost{padding:6px 10px!important}
}
/* 單元1說明段刪除後：編輯訊息為空時不佔位，有保存/錯誤訊息時照常顯示 */
html body #vocabEditMsg:empty,html body #slotEditMsg:empty{display:none!important}
"""
# 單元1課文 gloss 顯示：詞彙間以全形／分隔（多空格停頓保留額外空格），
# 詞彙 span 保留 data-w 供點看圖片例句；只覆寫顯示函式，不改儲存資料。
UNIT1_LESSON_GLOSS_JS = r"""
glossHtml=function(g){
 const parts=String(g||"").trim().split(/(\s+|[／\/]+)/);
 const toks=[],seps=[];
 parts.forEach(t=>{
  if(!t)return;
  if(/^[\s／\/]+$/.test(t)){if(toks.length&&seps.length<toks.length)seps.push(t);return;}
  toks.push(t);});
 return toks.map((t,i)=>{
  const w=t.replace(/[，。！？、：；「」『』…]/g,"");
  let sep="";
  if(i>0){const raw=seps[i-1]||" ";
   const extra=raw.replace(/[／\/]/g,"").length;
   sep="／"+" ".repeat(Math.max(0,extra-1));}
  return sep+'<span class="tok" data-w="'+lEsc(w)+'" title="點看圖片和例句">'+lEsc(t)+'</span>';
 }).join("");
};
"""

# 入口教室選擇防卡（2026-12-26 使用者：紅圈卡卡、有時無法勾選；只注入入口頁）：
# 1) renderRoomPick 改原地更新：清單沒變時不重建節點，點按進行中不會因
#    DOMContentLoaded/loadRoomNames 重建 <a> 而吃掉 click。
# 2) 點已選中的教室不重新載入；點其他教室先即時高亮再換頁。
PORTAL_ROOM_FIX_JS = r"""
/* 入口教室選擇：原地更新、不吃點擊、即時高亮 */
const _origRenderRoomPick=renderRoomPick;
renderRoomPick=function(){
 const nav=document.getElementById("roomPick");if(!nav)return;
 const want=["",...roomList()];
 const cur=[...nav.querySelectorAll("[data-room-pick]")].map(a=>a.getAttribute("data-room-pick"));
 if(cur.join(",")!==want.join(",")){_origRenderRoomPick();return;}
 nav.querySelectorAll("[data-room-pick]").forEach(a=>{
  const r=a.getAttribute("data-room-pick"),t=roomLabel(r);a.title=t;
  const sp=a.querySelector(".rp-name");if(sp&&sp.textContent!==t)sp.textContent=t;
  const on=ROOM===r;a.classList.toggle("on",on);
  if(on)a.setAttribute("aria-current","true");else a.removeAttribute("aria-current");});};
let _rpDown=null;
document.addEventListener("pointerdown",e=>{
 const a=e.target.closest&&e.target.closest("[data-room-pick]");
 _rpDown=a?{a:a,x:e.clientX,y:e.clientY}:null;},{passive:true});
document.addEventListener("pointerup",e=>{
 if(!_rpDown)return;const d=_rpDown;_rpDown=null;
 if(Math.abs(e.clientX-d.x)>10||Math.abs(e.clientY-d.y)>10)return; /* 滑動教室列不算點選 */
 document.querySelectorAll("[data-room-pick]").forEach(x=>{
  const on=x===d.a;x.classList.toggle("on",on);
  if(on)x.setAttribute("aria-current","true");else x.removeAttribute("aria-current");});},{passive:true});
document.addEventListener("pointercancel",()=>{_rpDown=null;},{passive:true});
document.addEventListener("click",e=>{
 const a=e.target.closest&&e.target.closest("[data-room-pick]");
 if(a&&a.getAttribute("data-room-pick")===ROOM)e.preventDefault(); /* 已在這間，不重載 */});
"""

# 刪除教室（2026-12-26 使用者指定，只注入第9冊入口，與增加/改名/重新複製整合）：
# - 編輯教室名稱時，每間教室旁有刪除鈕；共用版不可刪。
# - 刪除會先清除該教室 42 個雲端鍵＋初始化標記，再把房號寫入
#   book9RoomNames.deleted tombstone；之後本機/雲端聯集、舊名稱鍵、
#   預設教室1-4 都不能把已刪教室復活，增加教室也不重用已刪房號，
#   避免舊資料借新教室回來。刪目前教室成功後回共用版。
# - 只覆寫入口頁函式，不改共用 ROOM_JS，單元/綜合任務頁不變。
PORTAL_DELETE_ROOM_JS = r"""
/* 入口刪除教室：與增加/改名整合，tombstone 防復活 */
(function(){
 const validRoom=r=>/^[1-9][0-9]{0,2}$/.test(String(r));
 function cleanDeleted(src){const out={};
  if(src&&typeof src==="object"&&!Array.isArray(src))Object.entries(src).forEach(([r,ts])=>{
   if(validRoom(r))out[String(r)]=Number(ts)||Date.now();});
  return out;}
 function cleanNames(src,deleted){const out={};
  if(src&&typeof src==="object"&&!Array.isArray(src))Object.entries(src).forEach(([r,v])=>{
   const name=String(v==null?"":v).slice(0,20);
   if(validRoom(r)&&!deleted[String(r)]&&name.trim())out[String(r)]=name;});
  return out;}
 function cleanRooms(list,names,deleted,explicit){const set=new Set(explicit?[]:["1","2","3","4"]);
  (Array.isArray(list)?list:[]).concat(Object.keys(names||{})).forEach(r=>{
   r=String(r);if(validRoom(r)&&!deleted[r])set.add(r);});
  return[...set].sort((a,b)=>Number(a)-Number(b)).slice(0,50);}
 function normalize(state,explicit){
  state=(state&&typeof state==="object"&&!Array.isArray(state))?state:{};
  const deleted=cleanDeleted(state.deleted);
  const names=cleanNames(state.names,deleted);
  const rooms=cleanRooms(state.rooms,names,deleted,
   explicit===undefined?Array.isArray(state.rooms):explicit);
  return{names:names,rooms:rooms,deleted:deleted,ts:Number(state.ts)||0};}
 function sameState(a,b){return JSON.stringify([a.names,a.rooms,a.deleted])===
  JSON.stringify([b.names,b.rooms,b.deleted]);}
 try{const raw=JSON.parse(localStorage.getItem(LS_ROOM_NAMES)||"{}");
  if(raw&&typeof raw==="object")roomNames=normalize(raw);}catch(_){}
 if(ROOM&&roomNames.deleted&&roomNames.deleted[ROOM]){location.replace("index.html");return;}
 sanitizeRooms=function(list,names){
  return cleanRooms(list,names,roomNames.deleted||{},Array.isArray(list));};
 const origInit=_initAllRoomKeys;let initPromise=null,deletingRoom="";
 _initAllRoomKeys=function(){
  if(ROOM&&roomNames.deleted&&roomNames.deleted[ROOM])return Promise.resolve();
  if(!initPromise)initPromise=Promise.resolve().then(()=>origInit()).catch(()=>{});
  return initPromise;};
 function storeLocal(){try{localStorage.setItem(LS_ROOM_NAMES,JSON.stringify(roomNames));}catch(_){}}
 function putRoomNames(snapshot){
  return fetch(ROOM_FB+"/book9RoomNames.json",{method:"PUT",
   headers:{"Content-Type":"application/json"},body:snapshot})
   .then(r=>{if(!r.ok)throw new Error(r.status);});}
 persistRoomNames=function(){
  roomNames=normalize(Object.assign({},roomNames,{ts:Date.now()}));
  storeLocal();updateRoomNameDisplay();setRoomSaveNote("教室清單保存中…");
  clearTimeout(roomNamesTimer);
  const snapshot=JSON.stringify(roomNames);
  roomNamesTimer=setTimeout(()=>{putRoomNames(snapshot)
   .then(()=>setRoomSaveNote("教室清單・✓ 已保存"))
   .catch(()=>setRoomSaveNote("教室清單已保存（本機），雲端稍後再試"));},600);};
 function saveRoomNamesNow(){
  clearTimeout(roomNamesTimer);
  roomNames=normalize(Object.assign({},roomNames,
   {ts:Math.max(Date.now(),(roomNames.ts||0)+1)}),true);
  storeLocal();updateRoomNameDisplay();
  return putRoomNames(JSON.stringify(roomNames));}
 editRoomName=function(r,val){
  if(deletingRoom||(roomNames.deleted&&roomNames.deleted[r]))return;
  roomNames.names=roomNames.names||{};val=String(val).slice(0,20);
  if(val.trim())roomNames.names[r]=val;else delete roomNames.names[r];
  persistRoomNames();};
 renderRoomNameBox=function(){
  const box=document.getElementById("roomNameBox"),
   grid=document.getElementById("roomNameGrid"),
   btn=document.getElementById("roomNameToggle");
  if(btn)btn.textContent=editingRoomNames?"完成編輯":"✏️ 編輯教室名稱／刪除";
  if(!box||!grid)return;box.hidden=!editingRoomNames;if(!editingRoomNames)return;
  grid.textContent="";
  const rooms=roomList();
  if(!rooms.length){const p=document.createElement("p");p.className="rn-empty";
   p.textContent="目前沒有教室，點「＋增加教室」新增一間。";grid.appendChild(p);return;}
  rooms.forEach(r=>{
   const row=document.createElement("div");row.className="rn-row";
   const lab=document.createElement("label");lab.textContent="教室 "+r;
   const inp=document.createElement("input");inp.setAttribute("data-room-name",r);
   inp.value=(roomNames.names||{})[r]||"";inp.placeholder="教室 "+r;inp.maxLength=20;
   inp.disabled=!!deletingRoom;
   inp.addEventListener("input",()=>editRoomName(r,inp.value));
   lab.appendChild(inp);row.appendChild(lab);
   const del=document.createElement("button");del.type="button";del.className="rn-delete";
   del.textContent=deletingRoom===r?"刪除中…":"🗑 刪除";
   del.title="刪除"+roomLabel(r);del.setAttribute("aria-label","刪除"+roomLabel(r));
   del.disabled=!!deletingRoom;
   del.addEventListener("click",()=>deleteRoom(r,del));
   row.appendChild(del);grid.appendChild(row);});};
 toggleRoomNameEdit=function(){
  if(deletingRoom)return;editingRoomNames=!editingRoomNames;renderRoomNameBox();};
 addRoom=function(){
  if(deletingRoom)return;
  const rooms=roomList();
  if(rooms.length>=50){setRoomSaveNote("教室已達上限（50 間）");return;}
  const used=rooms.concat(Object.keys(roomNames.deleted||{}),
   Object.keys(roomNames.names||{})).map(Number).filter(n=>Number.isFinite(n));
  const next=Math.max(0,...used)+1;
  if(next>999){setRoomSaveNote("教室編號已用完，無法再增加");return;}
  roomNames.rooms=rooms.concat(String(next));editingRoomNames=true;
  persistRoomNames();renderRoomPick();renderRoomNameBox();
  setRoomSaveNote("已增加"+roomLabel(String(next))+"，可以幫它取老師代稱，再點上方按鈕進入");
  const inp=document.querySelector('[data-room-name="'+next+'"]');
  if(inp){inp.scrollIntoView({block:"center"});inp.focus();}};
 loadRoomNames=async function(){
  if(deletingRoom)return;
  try{const res=await fetch(ROOM_FB+"/book9RoomNames.json");
   if(!res.ok)return;const d=await res.json();
   const local=normalize(roomNames);
   if(!d||typeof d!=="object"){
    if(Object.keys(local.deleted).length){roomNames=local;persistRoomNames();}
    return;}
   const deleted=Object.assign({},local.deleted);
   Object.entries(cleanDeleted(d.deleted)).forEach(([r,ts])=>{
    deleted[r]=Math.max(deleted[r]||0,ts);});
   const names=cleanNames((d.ts||0)>local.ts?d.names:local.names,deleted);
   const rooms=cleanRooms(local.rooms.concat(Array.isArray(d.rooms)?d.rooms:[]),
    names,deleted,true);
   const merged={names:names,rooms:rooms,deleted:deleted,
    ts:Math.max(local.ts,Number(d.ts)||0)};
   roomNames=merged;storeLocal();
   if(ROOM&&deleted[ROOM]){location.replace("index.html");return;}
   renderRoomPick();renderRoomNameBox();updateRoomNameDisplay();
   if(!sameState(merged,normalize(d)))persistRoomNames();
  }catch(_){}};
 async function deleteRoom(r,btn){
  r=String(r);
  if(!validRoom(r)||deletingRoom||!roomList().includes(r))return;
  const label=roomLabel(r),current=ROOM===r;
  const msg="確定要刪除「"+label+"」嗎？\n\n"+
   "這間教室會從第9冊清單移除，它的課文、詞彙、劇本、練習圖片與任務卡等獨立編輯也會一併刪除，無法復原。\n"+
   "共用版和其他教室不受影響；刪除的編號不會再重用。"+
   (current?"\n\n你目前正在這間教室，刪除後會回到共用版。":"");
  if(!confirm(msg))return;
  deletingRoom=r;clearTimeout(roomNamesTimer);
  renderRoomNameBox();setRoomSaveNote("正在刪除「"+label+"」…");
  const before=JSON.parse(JSON.stringify(roomNames));
  try{
   if(current&&initPromise)await initPromise;
   const keys=[];
   ROOM_KEYS.forEach(k=>{keys.push(k+"_room"+r);keys.push(k+"_room"+r+"__init");});
   for(let i=0;i<keys.length;i+=14){
    await Promise.all(keys.slice(i,i+14).map(async k=>{
     const res=await fetch(ROOM_FB+"/"+k+".json",{method:"DELETE"});
     if(!res.ok)throw new Error(k+" "+res.status);}));}
   const names=Object.assign({},roomNames.names||{});delete names[r];
   const deleted=Object.assign({},roomNames.deleted||{});deleted[r]=Date.now();
   roomNames=normalize({names:names,rooms:roomList().filter(x=>x!==r),
    deleted:deleted,ts:Date.now()},true);
   await saveRoomNamesNow();
   try{const suffix="_room"+r,lsKeys=[];
    try{for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(k)lsKeys.push(k);}}catch(_){}
    if(!lsKeys.length)lsKeys.push(...Object.keys(localStorage));
    lsKeys.forEach(k=>{
     if(k!==LS_ROOM_NAMES&&(k.endsWith(suffix)||k.includes(suffix+"__init")))
      localStorage.removeItem(k);});}catch(_){}
   deletingRoom="";
   renderRoomPick();renderRoomNameBox();updateRoomNameDisplay();
   if(current){setRoomSaveNote("已刪除「"+label+"」，回到共用版…");
    location.replace("index.html");return;}
   setRoomSaveNote("已刪除「"+label+"」");
  }catch(e){
   roomNames=before;deletingRoom="";storeLocal();
   renderRoomPick();renderRoomNameBox();updateRoomNameDisplay();
   setRoomSaveNote("刪除失敗，教室清單未變更，請檢查網路後再試一次");}}
 window.deleteRoom=deleteRoom;
 renderRoomPick();renderRoomNameBox();
})();
"""

# --- 分頁注入（單元頁/綜合任務）：一次只顯示一個部分 ---
TAB_INJECT = """<style>
nav a.tab-on{background:var(--accent,#7c5cbf)!important;color:#fff!important;border-color:var(--accent,#7c5cbf)!important;font-weight:800}
.tab-hidden{display:none!important}
nav button.proj-btn{flex:none;font:inherit;font-size:14px;font-weight:800;padding:8px 14px;border-radius:999px;border:1.5px solid var(--accent,#7c5cbf);background:#fff;color:var(--dark,#333876);cursor:pointer;white-space:nowrap}
nav button.proj-btn.on{background:var(--accent,#7c5cbf);color:#fff}
body.proj-big .sent .g,body.proj-big .sent .g .tok{font-size:27px;line-height:1.55}
body.proj-big .sent .z{font-size:21px;line-height:1.6}
body.proj-big .card .w{font-size:30px}
body.proj-big .qa .q .g{font-size:clamp(34px,5vw,48px);line-height:1.5}
body.proj-big .qa .q .z{font-size:26px;line-height:1.6}
body.proj-big .qa .a .g{font-size:clamp(32px,4.4vw,43px);line-height:1.5}
body.proj-big .qa .a .z{font-size:25px;line-height:1.6}
body.proj-big .slotdesc{font-size:27px;line-height:1.65}
body.proj-big .patex .g{font-size:clamp(34px,5.4vw,48px);line-height:1.5}
body.proj-big .patex .z{font-size:clamp(26px,4vw,34px);line-height:1.6}
body.proj-big button.tok{font-size:25px;padding:12px 18px}
body.proj-big .line .g{font-size:24px;line-height:1.6}
body.proj-big .line .z,body.proj-big .line .t{font-size:20px;line-height:1.6}
body.proj-big .role,body.proj-big .role-tag{font-size:17px}
body.proj-big #qZh{font-size:27px;line-height:1.6}
body.proj-big .cat,body.proj-big .opt{font-size:19px}
body.proj-big .sec-desc{font-size:18px;line-height:1.7}
body.proj-big .sec-head h2,body.proj-big h2{font-size:clamp(27px,5.6vw,36px)}
body.proj-big .task-card .body{font-size:clamp(21px,4.4vw,26px);line-height:1.65}
body.proj-big .task-card .gloss .g{font-size:clamp(25px,5.6vw,33px);line-height:1.55}
body.proj-big .task-card .gloss .t{font-size:21px}
body.proj-big .script-line .g{font-size:clamp(23px,5vw,29px);line-height:1.6}
body.proj-big .script-line .t{font-size:20px;line-height:1.6}
body.proj-big .culture-card p,body.proj-big .culture-explain p,body.proj-big .culture-explain ul,body.proj-big .howto ol{font-size:20px;line-height:1.75}
body.proj-big .discuss-q{font-size:clamp(24px,5.2vw,30px);line-height:1.55}
body.proj-big #pop .word{font-size:52px}
body.proj-big #pop .ex .g{font-size:32px;line-height:1.55}
body.proj-big #pop .ex .z{font-size:25px;line-height:1.6}
body.proj-big .line .g,body.proj-big .qa .g,body.proj-big .patex .g,body.proj-big .script-line .g{overflow-wrap:anywhere}

@media(max-width:640px){body.proj-big .sent .g,body.proj-big .sent .g .tok{font-size:24px}body.proj-big .line .g{font-size:22px}body.proj-big .card .w{font-size:26px}body.proj-big button.tok{font-size:22px;padding:10px 14px}body.proj-big #pop .word{font-size:44px}}

#scriptBox .line,#scriptBox .script-line{cursor:pointer}
.patex{cursor:pointer}#dlgPop{position:fixed;inset:0;background:rgba(34,28,41,.45);backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);display:none;place-items:center;z-index:95;padding:16px;box-sizing:border-box}
#dlgPop.open{display:grid}
#dlgPop .box{background:#fff;border-radius:24px;padding:26px 28px 18px;max-width:760px;width:100%;max-height:94dvh;overflow-y:auto;scrollbar-width:none;box-sizing:border-box;text-align:center;position:relative;box-shadow:0 24px 70px rgba(34,28,41,.45);border-left:6px solid #b9cde4}
#dlgPop .box::-webkit-scrollbar{display:none;width:0;height:0}
#dlgPop .rolepill{display:inline-block;border-radius:999px;padding:6px 22px;font-size:19px;font-weight:900;color:#fff;background:#7797bc}
#dlgPop .g{font-size:clamp(30px,5.2vw,44px);font-weight:900;line-height:1.55;margin:22px 0 6px;overflow-wrap:anywhere;white-space:pre-wrap}
#dlgPop .z{font-size:clamp(20px,3vw,26px);color:#6b6f79;margin:12px 0 4px;line-height:1.6;white-space:pre-wrap}
#dlgPop .popnav{position:sticky;bottom:-1px;display:flex;align-items:center;justify-content:space-between;gap:10px;margin-top:18px;padding:12px 2px 2px;background:#fff}
#dlgPop .popnav button{min-height:48px;padding:8px 20px;border-radius:999px;font-size:17px;font-weight:800;margin:0;flex:1;max-width:220px;cursor:pointer}
#dlgPop .popnav button:disabled{opacity:.35;cursor:default}
#dlgPop .popcount{color:#6b6f79;font-size:15px;font-weight:800;white-space:nowrap}
#dlgPop .x{position:absolute;top:12px;right:12px;width:44px;height:44px;padding:0;margin:0;border-radius:50%;font-size:22px;line-height:1;cursor:pointer}
body.proj-big #dlgPop .g{font-size:clamp(38px,6vw,56px)}
body.proj-big #dlgPop .z{font-size:30px}
body.proj-big #dlgPop .rolepill{font-size:23px}
.dlgpop-hint{color:#8b91a1;font-size:14.5px;margin:6px 0 10px}
/* 綜合活動練習彈窗（2026-12-26）：圖上、題下、答案先隱藏 */
.qa.slotclick{cursor:pointer}
#slotPop{position:fixed;inset:0;background:rgba(34,28,41,.45);backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);display:none;place-items:center;z-index:96;padding:14px;box-sizing:border-box}
#slotPop.open{display:grid}
#slotPop .box{background:#fff;border-radius:24px;padding:18px 22px 14px;max-width:760px;width:100%;max-height:94dvh;overflow-y:auto;scrollbar-width:none;box-sizing:border-box;text-align:center;position:relative;box-shadow:0 24px 70px rgba(34,28,41,.45)}
#slotPop .box::-webkit-scrollbar{display:none;width:0;height:0}
#slotPop .badge2{display:inline-block;background:var(--c1,#f1edf6);color:var(--dark,#333876);border-radius:999px;padding:5px 16px;font-size:15px;font-weight:800}
#slotPop .popsecs{display:flex;gap:6px;justify-content:center;margin-top:10px;overflow-x:auto;scrollbar-width:none;padding:1px}
#slotPop .popsecs::-webkit-scrollbar{display:none;width:0;height:0}
#slotPop .popsecs button{flex:0 0 auto;min-height:34px;padding:5px 13px;border-radius:999px;font-size:14px;font-weight:800;margin:0;cursor:pointer;background:#fff;color:var(--dark,#333876);border:1.5px solid var(--c2,#e7def1);white-space:nowrap}
#slotPop .popsecs button.sel{background:var(--ac,#a98fd8);color:#fff;border-color:transparent;box-shadow:0 4px 12px rgba(34,28,41,.18)}
#slotPop img{display:block;margin:12px auto 0;width:100%;height:min(40dvh,calc(94dvh - 360px));max-height:min(40dvh,calc(94dvh - 360px));object-fit:contain;border-radius:16px;background:transparent}
#slotPop .noimg{margin-top:12px;padding:36px 0;color:var(--muted,#8b91a1);font-size:19px;background:var(--c1,#f1edf6);border-radius:16px}
#slotPop .qa{margin-top:14px;text-align:left}
#slotPop .popnav{position:sticky;bottom:-1px;display:flex;align-items:center;justify-content:space-between;gap:10px;margin-top:14px;padding:10px 2px 2px;background:#fff}
#slotPop .popnav button{min-height:46px;padding:8px 20px;border-radius:999px;font-size:17px;font-weight:800;margin:0;flex:1;max-width:220px;cursor:pointer}
#slotPop .popnav button:disabled{opacity:.35;cursor:default}
#slotPop .popcount{color:var(--muted,#8b91a1);font-size:15px;font-weight:800;white-space:nowrap}
#slotPop .x{position:absolute;top:12px;right:12px;width:44px;height:44px;padding:0;margin:0;border-radius:50%;font-size:22px;line-height:1;cursor:pointer}
body.proj-big #slotPop img{height:min(34dvh,calc(94dvh - 430px));max-height:min(34dvh,calc(94dvh - 430px))}
@media(max-width:640px){#slotPop{padding:10px}#slotPop .box{padding:16px 14px 12px;border-radius:20px}#slotPop img{height:min(36dvh,calc(94dvh - 380px));max-height:min(36dvh,calc(94dvh - 380px))}#slotPop .popnav{gap:8px}#slotPop .popnav button{min-height:44px;padding:7px 10px;font-size:16px}#slotPop .x{top:10px;right:10px;width:42px;height:42px;font-size:20px}}
#slotPop .popsecs{width:fit-content;max-width:100%;margin-left:auto;margin-right:auto;justify-content:flex-start}
#slotPop .badge2{max-width:calc(100% - 58px);box-sizing:border-box}
.actpop-start{margin:2px 0 12px;min-height:44px;padding:9px 20px;border-radius:999px;font-size:16px;cursor:pointer}
#slotPop .actpop-card{display:none;margin-top:14px;padding:38px 20px 34px;border-radius:20px;background:linear-gradient(150deg,var(--c1,#f1edf6),#fff 72%);border:1px solid var(--c2,#e7def1);box-sizing:border-box}
#slotPop .actpop-kicker{display:inline-block;background:var(--accent,#7c5cbf);color:#fff;border-radius:999px;padding:6px 20px;font-size:17px;font-weight:900}
#slotPop .actpop-title{font-size:clamp(46px,9vw,68px);font-weight:900;color:var(--dark,#333876);line-height:1.25;margin-top:24px;overflow-wrap:anywhere}
#slotPop .actpop-formula{font-size:clamp(24px,4.2vw,34px);font-weight:900;color:var(--dark,#333876);line-height:1.45;margin-top:18px;padding-bottom:20px;border-bottom:2px dashed var(--c2,#e7def1);overflow-wrap:anywhere;white-space:pre-wrap}
#slotPop .actpop-sub{font-size:clamp(17px,2.8vw,22px);font-weight:800;color:var(--sub,#6b6f79);line-height:1.5;margin-top:10px;overflow-wrap:anywhere}
#slotPop .actpop-hint{font-size:16px;color:var(--muted,#8b91a1);margin-top:22px}
#slotPop .actpop-ex{text-align:center;margin-top:22px}
#slotPop .actpop-ex .g{font-size:clamp(30px,5.4vw,44px);font-weight:900;color:var(--dark,#333876);line-height:1.55;overflow-wrap:anywhere;white-space:pre-wrap}
#slotPop .actpop-ex .z{font-size:clamp(20px,3.2vw,26px);color:#6b6f79;line-height:1.6;margin-top:12px;overflow-wrap:anywhere;white-space:pre-wrap}
body.proj-big #slotPop .actpop-title{font-size:clamp(56px,10vw,82px)}
body.proj-big #slotPop .actpop-formula{font-size:clamp(30px,5vw,42px)}
body.proj-big #slotPop .actpop-ex .g{font-size:clamp(38px,6.4vw,56px)}
body.proj-big #slotPop .actpop-ex .z{font-size:30px}
@media(max-width:640px){#slotPop .actpop-card{padding:28px 14px 26px}#slotPop .actpop-title{font-size:48px}#slotPop .actpop-formula{font-size:25px}.actpop-start{width:100%;font-size:15px;padding:9px 10px}}
@media(max-width:640px){#dlgPop{padding:10px}#dlgPop .box{padding:20px 16px 14px;border-radius:20px}#dlgPop .g{font-size:30px}#dlgPop .z{font-size:20px}#dlgPop .popnav{gap:8px}#dlgPop .popnav button{min-height:46px;padding:7px 10px;font-size:16px}#dlgPop .x{top:10px;right:10px;width:42px;height:42px;font-size:20px}}
/* 2026-12-26 手機排版修正：分頁單列滑動、五站地圖不裁切 */
nav{flex-wrap:nowrap!important;overflow-x:auto!important;overflow-y:hidden!important;scrollbar-width:none;-webkit-overflow-scrolling:touch;box-sizing:border-box;max-width:100%}
nav::-webkit-scrollbar{display:none}
nav a,nav button.proj-btn{flex:0 0 auto!important;white-space:nowrap}
nav.mnav,nav.pill{border-radius:26px!important}
/* 2026-12-26 分頁列美化：統一小膠囊、單列滑動、右緣淡出提示 */
nav{gap:6px!important;align-items:center!important;scroll-padding:8px}
nav.mnav,nav.pill{padding:7px 8px!important;border-radius:999px!important;background:rgba(255,255,255,.88)!important;border:1px solid rgba(166,172,187,.28)!important;box-shadow:0 4px 16px rgba(93,100,117,.08)}
nav a,nav button.proj-btn{display:inline-flex!important;align-items:center!important;justify-content:center!important;flex:0 0 auto!important;height:36px!important;min-height:36px!important;padding:0 13px!important;margin:0!important;box-sizing:border-box!important;border-radius:999px!important;border:1.5px solid rgba(166,172,187,.35)!important;background:rgba(255,255,255,.78)!important;color:var(--dark,#333876)!important;font-size:14px!important;font-weight:700!important;line-height:1!important;white-space:nowrap!important;text-decoration:none!important;box-shadow:none!important}
nav a.home{background:var(--c1,#f1edf6)!important;color:var(--dark,#333876)!important}
nav a:hover,nav button.proj-btn:hover{background:#fff!important;filter:none!important}
nav a.tab-on,nav button.proj-btn.on{background:var(--accent,#7c5cbf)!important;color:#fff!important;border-color:var(--accent,#7c5cbf)!important;font-weight:800!important}
nav.nav-scrollable:not(.nav-end){-webkit-mask-image:linear-gradient(90deg,#000 calc(100% - 30px),transparent);mask-image:linear-gradient(90deg,#000 calc(100% - 30px),transparent)}
@media(max-width:640px){nav a,nav button.proj-btn{height:34px!important;min-height:34px!important;padding:0 11px!important;font-size:13.5px!important}}
.journey{box-sizing:border-box;max-width:100%;overflow:hidden}
.journey h2,.journey .hint{text-wrap:balance}
.journey-track{grid-template-columns:repeat(5,minmax(0,1fr))!important;gap:4px}
.journey-track::before{top:calc(clamp(42px,13vw,54px)/2 - 3px)}
.station-btn{min-width:0;width:100%;padding:0!important}
.station-dot{width:clamp(42px,13vw,54px);height:clamp(42px,13vw,54px);flex:none;box-sizing:border-box;display:flex!important;align-items:center!important;justify-content:center!important;padding:0!important;line-height:1!important;text-align:center}
.station-emoji{display:flex;align-items:center;justify-content:center;width:1em;height:1em;line-height:1;text-align:center;transform:translateY(-.03em)}
.station-name{min-width:0;overflow-wrap:break-word;word-break:normal;text-wrap:balance;padding:0 1px}
.station-unit,.station-progress{width:100%;text-align:center;font-size:11.5px;letter-spacing:0}
.station-stamp{right:2px;top:-6px}
@media(max-width:640px){.journey{padding:16px 8px 12px}.station-name{font-size:clamp(11.5px,3.4vw,13.5px)}.station-unit,.station-progress{font-size:11px}}
/* 2026-12-26 綜合活動主頁清爽整理：小說明、等寬膠囊、緊湊卡片 */
#act{padding:18px 18px 20px}
#act .sec-head{margin:0 0 2px}
#act .act-intro{font-size:13px;line-height:1.55;color:var(--dim,#55657c);margin:2px 0 10px}
#act .actpop-start{display:flex;align-items:center;justify-content:center;width:100%;min-height:38px;margin:0 0 10px;padding:7px 14px;border-radius:999px;font-size:14.5px;font-weight:800;line-height:1.25;box-shadow:0 3px 10px rgba(93,100,117,.12)}
#act .patbtns{display:grid;grid-template-columns:repeat(auto-fit,minmax(0,1fr));gap:7px;margin:0 0 12px}
#act .patbtns button{height:38px;min-height:38px;margin:0;padding:0 8px;font-size:15px;line-height:1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#act #patterns .task-head{display:flex;flex-wrap:nowrap;align-items:center;gap:8px;margin:0 0 8px}
#act .pathead{flex:1 1 auto;min-width:0;margin:0;font-size:clamp(19px,4.6vw,24px);line-height:1.35;overflow-wrap:anywhere}
#act #patterns .task-btns{flex:0 0 auto;display:flex;flex-wrap:nowrap;align-items:center;gap:5px;margin-left:auto}
#act #patterns .task-btns button{height:30px;min-height:30px;margin:0;padding:0 9px;font-size:12px;font-weight:600;line-height:1;white-space:nowrap;color:var(--dim,#55657c);background:rgba(255,255,255,.6);border:1px solid var(--line,#e3dee9);box-shadow:none}
#act .patmsg{font-size:11.5px;line-height:1.4;color:var(--dim,#55657c);text-align:right;margin:-2px 0 5px}
#act .patmsg:empty{display:none}
#act .patex{padding:12px 14px;margin:0 0 8px;border-radius:15px}
#act .patex .g{font-size:clamp(22px,5vw,29px);line-height:1.4}
#act .patex .z{font-size:16.5px;line-height:1.45;margin-top:3px}
#act #slotBtns{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px;margin:16px 0 10px;padding-top:14px;border-top:1px solid var(--line,#e3dee9)}
#act #slotBtns button{height:38px;min-height:38px;margin:0;padding:0 6px;font-size:14.5px;line-height:1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#act .slothead{font-size:22px;line-height:1.35;margin:0 0 2px}
#act .slotdesc{font-size:15.5px;line-height:1.55;color:var(--dim,#55657c);margin:0 0 10px}
#act .slotwrap{gap:10px}
#act .slotimg{border-radius:14px}
#act .imgtools{display:flex;flex-wrap:wrap;align-items:center;gap:7px;margin-top:8px}
#act .imgbtn{height:32px;min-height:32px;padding:0 11px;font-size:12.5px;font-weight:600;line-height:1;color:var(--dim,#55657c);background:rgba(255,255,255,.6);border:1px solid var(--line,#e3dee9);box-shadow:none}
#act .qnav{display:flex;flex-wrap:nowrap;align-items:center;gap:5px;margin-left:auto}
#act .qnav button{height:34px;min-height:34px;margin:0;padding:0 10px;font-size:13.5px;line-height:1;white-space:nowrap}
#act .qnav .qnum{flex:0 0 34px;width:34px;padding:0}
#act .qhead{display:flex;flex-wrap:nowrap;align-items:center;gap:8px;margin:0}
#act .qcount{font-size:16px;line-height:1.35;margin:0;white-space:nowrap}
#act .qtools{display:flex;flex-wrap:nowrap;gap:5px;margin-left:auto}
#act .qtools button{height:30px;min-height:30px;margin:0;padding:0 9px;font-size:12px;font-weight:600;line-height:1;white-space:nowrap;color:var(--dim,#55657c);background:rgba(255,255,255,.6);border:1px solid var(--line,#e3dee9);box-shadow:none}
#act .qa{padding:14px 15px;border-radius:15px}
#act .qa .q .g{font-size:clamp(23px,5.2vw,31px);line-height:1.45}
#act .qa .q .z{font-size:16px;line-height:1.5;margin-top:3px}
#act .qa .a{margin-top:10px}
#act .qa .a .g{font-size:clamp(21px,4.6vw,28px);line-height:1.45}
#act .qa .a .z{font-size:15.5px;line-height:1.5;margin-top:3px}
#act .qa>button{height:34px;min-height:34px;margin:10px 0 0;padding:0 14px;font-size:14px;line-height:1}
#act .ordedit{padding:12px;border-radius:14px;margin:8px 0}
#act .ordedit label{font-size:14px;margin:7px 0 3px}
#act .ordedit input[type=text]{padding:7px 9px;font-size:15px}
@media(max-width:640px){#act{padding:15px 13px 17px}#act .patbtns button{font-size:14px}#act #slotBtns button{font-size:13.5px}#act .pathead{font-size:19px}#act #patterns .task-btns button{padding:0 7px}#act .qnav{margin-left:0}#act .imgtools{justify-content:space-between}}
/* 2026-12-26 填滿按鈕改輕盈粉嫩漸層＋句型四鈕同一列 */
nav a.tab-on,nav button.proj-btn.on,button.sel,.chips button.sel,#slotPop .popsecs button.sel,.station-tab.active,.opt.sel{background:linear-gradient(135deg,#fff 0%,color-mix(in srgb,var(--accent,#7c5cbf) 20%,#fff) 52%,color-mix(in srgb,var(--accent,#7c5cbf) 36%,#fff) 100%)!important;color:var(--dark,#333876)!important;border-color:color-mix(in srgb,var(--accent,#7c5cbf) 52%,#fff)!important;font-weight:800!important;box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--accent,#7c5cbf) 30%,#fff),0 3px 10px rgba(93,100,117,.10)!important}
.station-tab.active{background:linear-gradient(135deg,#fff 0%,var(--sc-soft,#f1edf6) 52%,color-mix(in srgb,var(--sc,#a98fd8) 34%,#fff) 100%)!important;border-color:color-mix(in srgb,var(--sc,#a98fd8) 58%,#fff)!important}
button.primary{background:linear-gradient(135deg,#fff 0%,color-mix(in srgb,var(--accent,#7c5cbf) 28%,#fff) 52%,color-mix(in srgb,var(--accent,#7c5cbf) 46%,#fff) 100%)!important;color:var(--dark,#333876)!important;border-color:color-mix(in srgb,var(--accent,#7c5cbf) 58%,#fff)!important;font-weight:800!important;box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--accent,#7c5cbf) 34%,#fff),0 3px 10px rgba(93,100,117,.12)!important}
button.primary:hover{filter:none!important;background:linear-gradient(135deg,#fff 0%,color-mix(in srgb,var(--accent,#7c5cbf) 34%,#fff) 52%,color-mix(in srgb,var(--accent,#7c5cbf) 54%,#fff) 100%)!important}
nav a.home{background:linear-gradient(135deg,#fff,var(--c1,#f1edf6))!important;color:var(--dark,#333876)!important;border-color:color-mix(in srgb,var(--accent,#7c5cbf) 42%,#fff)!important}
#slotPop .actpop-kicker{background:linear-gradient(135deg,color-mix(in srgb,var(--accent,#7c5cbf) 30%,#fff),color-mix(in srgb,var(--accent,#7c5cbf) 48%,#fff))!important;color:var(--dark,#333876)!important;border:1px solid color-mix(in srgb,var(--accent,#7c5cbf) 45%,#fff)}
#dlgPop .rolepill{background:linear-gradient(135deg,#fff,color-mix(in srgb,var(--accent,#7c5cbf) 26%,#fff))!important;color:#333876!important;border:1px solid color-mix(in srgb,var(--accent,#7c5cbf) 45%,#fff)}
.mbtn,.mbtn.station{background:linear-gradient(135deg,#fff,color-mix(in srgb,var(--sc,#7c5cbf) 30%,#fff) 55%,color-mix(in srgb,var(--sc,#7c5cbf) 48%,#fff))!important;color:var(--dark,#333876)!important;border:1px solid color-mix(in srgb,var(--sc,#7c5cbf) 52%,#fff)!important;box-shadow:0 3px 10px rgba(93,100,117,.12)!important}
.mbtn:hover,.mbtn.station:hover{background:linear-gradient(135deg,#fff,color-mix(in srgb,var(--sc,#7c5cbf) 38%,#fff) 55%,color-mix(in srgb,var(--sc,#7c5cbf) 58%,#fff))!important}
.card-type,.discuss-tag,.culture-explain-chevron,.room-badge{background:linear-gradient(135deg,#fff,color-mix(in srgb,var(--sc,#7c5cbf) 26%,#fff) 60%,color-mix(in srgb,var(--sc,#7c5cbf) 42%,#fff))!important;color:var(--dark,#333876)!important;border:1px solid color-mix(in srgb,var(--sc,#7c5cbf) 45%,#fff)}
.station-btn.active .station-dot{background:linear-gradient(135deg,#fff,var(--sc-soft,#f1edf6) 55%,color-mix(in srgb,var(--sc,#a98fd8) 38%,#fff))!important}
.portal-back{background:linear-gradient(135deg,#fff,color-mix(in srgb,var(--accent,#7c5cbf) 26%,#fff) 60%,color-mix(in srgb,var(--accent,#7c5cbf) 42%,#fff))!important;color:var(--dark,#333876)!important;border:1px solid color-mix(in srgb,var(--accent,#7c5cbf) 48%,#fff);box-shadow:0 3px 10px rgba(93,100,117,.10)!important}
#act .patbtns{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px;margin:0 0 12px}
#act .patbtns button{height:38px;min-height:38px;margin:0;padding:0 5px;font-size:13.5px;line-height:1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#act .patbtns button.pat-tool{font-size:12.5px;font-weight:600;color:var(--dim,#55657c);background:rgba(255,255,255,.62);border:1px solid var(--line,#e3dee9);box-shadow:none}
#act .patbtns button.pat-tool:hover{background:#fff;color:var(--dark,#333876)}
@media(max-width:640px){#act .patbtns{gap:5px}#act .patbtns button{font-size:12.5px;padding:0 3px}#act .patbtns button.pat-tool{font-size:12px}}

/* 2026-12-26 清爽整理：黃綠藍紫主色、粉只作小點綴，淺漸層取代重實色填充 */
.imgbtn{background:linear-gradient(135deg,#fff,color-mix(in srgb,var(--accent,#7c5cbf) 22%,#fff) 55%,color-mix(in srgb,var(--accent,#7c5cbf) 40%,#fff))!important;color:var(--dark,#333876)!important;border:1px solid color-mix(in srgb,var(--accent,#7c5cbf) 48%,#fff)!important;box-shadow:0 3px 10px rgba(93,100,117,.10)!important}
.station-stamp{background:linear-gradient(135deg,#fff,color-mix(in srgb,var(--sc,#a98fd8) 34%,#fff))!important;color:var(--dark,#333876)!important;border:1px solid color-mix(in srgb,var(--sc,#a98fd8) 52%,#fff);box-shadow:0 3px 8px rgba(93,100,117,.14)!important}
.role-tag{color:#4c5261!important;border:1px solid rgba(255,255,255,.85);box-shadow:inset 0 0 0 1px rgba(93,100,117,.14)}
.cat-box h3 .from,.cat-box .from{background:linear-gradient(135deg,#fff,color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 26%,#fff) 60%,color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 42%,#fff))!important;color:#333876!important;border:1px solid color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 45%,#fff)}
.task-card::before{background:linear-gradient(90deg,color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 35%,#fff),color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 60%,#fff))!important}
.journey-track::before{background:linear-gradient(90deg,color-mix(in srgb,var(--accent,#7c5cbf) 30%,#fff),color-mix(in srgb,var(--accent,#7c5cbf) 55%,#fff))!important}
.journey-track::before{opacity:.8}
.mhero h1{background:linear-gradient(92deg,#333876,var(--accent,#7c5cbf))!important;-webkit-background-clip:text!important;background-clip:text!important;color:transparent!important}
.task-card{border:2px solid color-mix(in srgb,var(--sc,#a98fd8) 46%,#fff)!important;box-shadow:0 10px 28px rgba(93,100,117,.12)!important}
.culture-card{border-top:6px solid color-mix(in srgb,var(--sc,#a98fd8) 52%,#fff)!important;box-shadow:0 8px 24px rgba(93,100,117,.10)!important}
.station-tab{border-color:color-mix(in srgb,var(--sc,#a98fd8) 52%,#fff)!important}
.station-dot{border-color:color-mix(in srgb,var(--sc,#a98fd8) 56%,#fff)!important;background:linear-gradient(135deg,#fff,var(--sc-soft,#f1edf6))!important;box-shadow:0 4px 12px rgba(93,100,117,.12)!important}
.done-badge{border-color:color-mix(in srgb,var(--sc,#a98fd8) 58%,#fff)!important;color:var(--dark,#333876)!important;background:linear-gradient(135deg,rgba(255,255,255,.92),var(--sc-soft,#f1edf6))!important}
.card-chip.current{background:linear-gradient(135deg,#fff,var(--sc-soft,#f1edf6))!important;border-color:color-mix(in srgb,var(--sc,#a98fd8) 56%,#fff)!important}
.discuss-box{border-color:color-mix(in srgb,var(--sc,#a98fd8) 52%,#fff)!important}
.journey,.culture-explain,.howto,.cat-box{box-shadow:0 8px 24px rgba(93,100,117,.10)!important}
/* 按鈕統一：膠囊、等高、置中（詞彙拖曳鈕/站點/關閉鈕/摺疊鈕維持原樣） */
button:not(.tok):not(.station-btn):not(.x):not(.culture-explain-toggle){display:inline-flex;align-items:center;justify-content:center;gap:6px;line-height:1.25}
.chips{display:flex;flex-wrap:wrap;gap:7px;align-items:center}
.chips button{margin:0;min-height:38px;padding:7px 16px}
.opt,.card-chip{display:inline-flex;align-items:center;justify-content:center;min-height:36px;padding:6px 15px;line-height:1.25}
.mbtn{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:10px 24px;line-height:1.25}
.imgbtn{display:inline-flex;align-items:center;justify-content:center;min-height:38px;padding:8px 18px;font-size:15px;line-height:1.25}
#act .imgbtn{min-height:32px}
button:focus-visible,a:focus-visible,.imgbtn:focus-visible{outline:2px solid color-mix(in srgb,var(--accent,#7c5cbf) 55%,#fff);outline-offset:2px}
/* 卡片與間距統一 */
.card{border-radius:18px;padding:12px 10px 11px;box-shadow:0 4px 16px rgba(93,100,117,.07)}
.grid{gap:12px}
.qa,.patex{border-radius:18px}
.sent,.line,.script-line{border-radius:14px}
.cat,.cat-box,.culture-card{border-radius:18px}
.sec-head{gap:8px 12px;margin-bottom:10px}
section{margin-top:34px}
.mwrap section.block{margin-top:34px}
.card-chips{gap:7px}
@media(max-width:640px){section{margin-top:26px}.mwrap section.block{margin-top:26px}.chips{gap:6px}.chips button{min-height:36px;padding:6px 13px}.mbtn{min-height:42px;padding:9px 20px}}

</style>
<script>
(function(){
var PANES={lesson:["video","lesson"],vocab:["vocab"],act:["act"],order:["order"],task:["task"],
 cards:["journey","cards"],script:["script"],culture:["culture"],howto:["howto"]};
var LABEL={lesson:"課文",vocab:"詞彙",act:"綜合活動",order:"語序練習",task:"任務卡",
 cards:"任務卡",script:"大挑戰",culture:"聾人文化",howto:"玩法說明"};
var nav=document.querySelector("nav:not(.room-pick)");
if(!nav)return;
var tabs={};
nav.querySelectorAll('a[href^="#"]').forEach(function(a){
 var id=a.getAttribute("href").slice(1);
 if(id==="video"){a.remove();return;}
 if(!PANES[id]||!document.getElementById(id))return;
 a.textContent=LABEL[id]||a.textContent;
 a.setAttribute("role","tab");a.dataset.tab=id;tabs[id]=a;
 a.addEventListener("click",function(e){e.preventDefault();setTab(id,true);});
});
var keys=Object.keys(tabs);if(!keys.length)return;
var cur=keys[0];
var hash=(location.hash||"").slice(1);
if(hash==="video")hash="lesson";
if(tabs[hash])cur=hash;
function setTab(id,scroll){
 if(!tabs[id])return;cur=id;
 keys.forEach(function(k){
  tabs[k].classList.toggle("tab-on",k===id);
  tabs[k].setAttribute("aria-selected",k===id?"true":"false");
  PANES[k].forEach(function(sid){var el=document.getElementById(sid);
   if(el)el.classList.toggle("tab-hidden",k!==id);});
 });
 var at=tabs[id];if(at){var al=at.offsetLeft,ar=al+at.offsetWidth;
  if(al<nav.scrollLeft+8)nav.scrollLeft=Math.max(0,al-8);
  else if(ar>nav.scrollLeft+nav.clientWidth-8)nav.scrollLeft=ar-nav.clientWidth+8;}
 if(scroll){var y=nav.getBoundingClientRect().top+window.scrollY-4;
  window.scrollTo({top:Math.max(0,y),behavior:"smooth"});}
}
window.setTab=setTab;
var projBtn=document.createElement("button");
projBtn.type="button";projBtn.className="proj-btn";
function setProj(on){
 document.body.classList.toggle("proj-big",on);
 projBtn.classList.toggle("on",on);
 projBtn.textContent=on?"一般字體":"投影大字";
 projBtn.setAttribute("aria-pressed",on?"true":"false");
 try{localStorage.setItem("tsl-proj-big",on?"1":"0");}catch(e){}
}
projBtn.addEventListener("click",function(){setProj(!document.body.classList.contains("proj-big"));});
nav.appendChild(projBtn);
function navFade(){var can=nav.scrollWidth>nav.clientWidth+2;
 nav.classList.toggle("nav-scrollable",can);
 nav.classList.toggle("nav-end",!can||nav.scrollLeft+nav.clientWidth>=nav.scrollWidth-2);}
nav.addEventListener("scroll",navFade,{passive:true});
window.addEventListener("resize",navFade);
requestAnimationFrame(navFade);setTimeout(navFade,300);
var projSaved=false;try{projSaved=localStorage.getItem("tsl-proj-big")==="1";}catch(e){}
setProj(projSaved);
setTab(cur,false);
["goStation","openCard"].forEach(function(fn){
 if(typeof window[fn]==="function"){var orig=window[fn];
  window[fn]=function(){setTab("cards",false);return orig.apply(this,arguments);};}
});

/* 對話劇本句子彈窗：點一句放大，上一句/下一句切換（編輯模式不開） */
var dlgRows=[],dlgIdx=-1;
var dlgPop=document.createElement("div");dlgPop.id="dlgPop";
dlgPop.innerHTML='<div class="box" role="dialog" aria-label="對話句子">'
 +'<button type="button" class="x" aria-label="關閉">✕</button>'
 +'<span class="rolepill"></span><div class="g"></div><div class="z"></div>'
 +'<div class="popnav"><button type="button" class="prev">‹ 上一句</button>'
 +'<span class="popcount"></span><button type="button" class="next">下一句 ›</button></div></div>';
document.body.appendChild(dlgPop);
var scriptBox=document.getElementById("scriptBox");
if(scriptBox){var hint=document.createElement("p");hint.className="dlgpop-hint";
 hint.textContent="點一句放大看，彈窗裡可直接切換上一句／下一句。";
 scriptBox.parentNode.insertBefore(hint,scriptBox);}
function dlgCollect(row){
 var sel="#scriptBox .line,#scriptBox .script-line";
 return Array.prototype.slice.call(document.querySelectorAll(sel))
  .filter(function(r){return !r.querySelector("input,select,textarea");});}
function dlgRender(){
 var row=dlgRows[dlgIdx];if(!row){dlgClose();return;}
 var roleEl=row.querySelector(".role,.role-tag");
 var gEl=row.querySelector(".g"),zEl=row.querySelector(".z,.t");
 var pill=dlgPop.querySelector(".rolepill");
 pill.textContent=roleEl?roleEl.textContent.trim():"句型範例";pill.style.display="";
 if(roleEl)pill.style.background=getComputedStyle(roleEl).backgroundColor;
 var box=dlgPop.querySelector(".box");
 box.style.borderLeftColor=getComputedStyle(row).borderLeftColor;
 box.style.background=getComputedStyle(row).backgroundColor;
 dlgPop.querySelector(".g").textContent=gEl?gEl.textContent.replace(/\\s*（已修改）\\s*$/,"").trim():"";
 var z=dlgPop.querySelector(".z");
 z.textContent=zEl?zEl.textContent.trim():"";z.style.display=z.textContent?"":"none";
 dlgPop.querySelector(".popcount").textContent="第 "+(dlgIdx+1)+" / 共 "+dlgRows.length+" 句";
 dlgPop.querySelector(".prev").disabled=dlgIdx<=0;
 dlgPop.querySelector(".next").disabled=dlgIdx>=dlgRows.length-1;
 box.scrollTop=0;}
function dlgOpen(i,row){dlgRows=dlgCollect(row);if(!dlgRows.length)return;
 dlgIdx=Math.max(0,Math.min(i,dlgRows.length-1));
 dlgRender();dlgPop.classList.add("open");}
function dlgClose(){dlgIdx=-1;dlgPop.classList.remove("open");}
function dlgStep(d){if(dlgIdx<0)return;var i=dlgIdx+d;
 if(i<0||i>=dlgRows.length)return;dlgIdx=i;dlgRender();}
dlgPop.querySelector(".x").addEventListener("click",dlgClose);
dlgPop.querySelector(".prev").addEventListener("click",function(){dlgStep(-1);});
dlgPop.querySelector(".next").addEventListener("click",function(){dlgStep(1);});
dlgPop.addEventListener("click",function(e){if(e.target===dlgPop)dlgClose();});
document.addEventListener("click",function(e){
 if(dlgPop.classList.contains("open"))return;
 var row=e.target.closest?e.target.closest("#scriptBox .line,#scriptBox .script-line"):null;
 if(!row)return;
 if(e.target.closest("button,input,select,textarea,a,label"))return;
 if(row.querySelector("input,select,textarea"))return;
 var rows=dlgCollect(row),i=rows.indexOf(row);if(i>=0)dlgOpen(i,row);});
document.addEventListener("keydown",function(e){
 if(!dlgPop.classList.contains("open"))return;
 var t=e.target;if(t&&/INPUT|TEXTAREA|SELECT/.test(t.tagName||""))return;
 if(e.key==="Escape")dlgClose();
 else if(e.key==="ArrowRight")dlgStep(1);
 else if(e.key==="ArrowLeft")dlgStep(-1);});
var _dlgTouchX=null;
dlgPop.addEventListener("touchstart",function(e){_dlgTouchX=e.changedTouches[0].clientX;},{passive:true});
dlgPop.addEventListener("touchend",function(e){if(_dlgTouchX===null)return;
 var dx=e.changedTouches[0].clientX-_dlgTouchX;_dlgTouchX=null;
 if(Math.abs(dx)>50)dlgStep(dx<0?1:-1);},{passive:true});
window.__dlgPop={open:dlgOpen,step:dlgStep,close:dlgClose,
 isOpen:function(){return dlgPop.classList.contains("open");},
 idx:function(){return dlgIdx;},count:function(){return dlgRows.length;}};
})();
</script>"""

TAB_INJECT=TAB_INJECT.replace("</style>",PASTEL_CSS+"</style>",1)

FB="https://tsl-learning-5681f-default-rtdb.asia-southeast1.firebasedatabase.app"

_HERO_CACHE={}
def hero_uri(name):
    # push-files only accepts UTF-8, so embed hero jpg as base64 data URI
    if name not in _HERO_CACHE:
        with open(os.path.join(OUT,name),"rb") as f:
            _HERO_CACHE[name]="data:image/jpeg;base64,"+base64.b64encode(f.read()).decode("ascii")
    return _HERO_CACHE[name]

U=[
dict(n=1,title="狗狗身體不舒服",c1="#efe9fb",c2="#d3c2f0",ac="#7c5cbf",dark="#333876",
 video="1mQ4aRijPELP12vTLgczW3L4KlY2aPqDQ",start=273,times=[283.8,288.5,293.7,296.6,301.8,305.8,309.8,315.0,316.9,324.7,330.3],
 lesson=[("我 狗 身體 不對 好像，","我的小狗好像身體不對勁，"),("牠 吃 不，(狗)走路 不，","牠不想吃東西，也不想走動，"),("牠 生病 可能。","牠可能是生病了。"),("最近 我 頭 痛 發燒 一點點，","我最近頭痛、有點發燒，"),("吃飯 不，睡覺 不成，","不想吃飯，也睡不著覺，"),("我 感冒 可能。","我可能感冒了。"),("爸爸 帶 我 去 看醫生，","爸爸帶我去看醫生，"),("醫生 告訴(我)：","醫生說："),("「服藥 按時，病 痊癒 快 可以。」","「按時吃藥，病就會好得快。」"),("狗 我 帶 去 看醫生 要 一樣，","我也要帶小狗去看醫生，"),("希望 牠 病 痊癒 快。","希望牠的病趕快好起來。")],
 vocab=["生病","病","頭痛","發燒","感冒","醫生","醫師","看醫生","就醫","告訴(我)","藥","服藥","痊癒","按時","好像","像","可能","一點點","希望","(狗)走路","帶","要"],
 patterns=[("人＋做某事＋不（沒有意願）",[("弟弟 服藥 按時 不。","弟弟不按時服藥。"),("哥哥 去 菜市場 菜 買 不。","哥哥不去菜市場買菜。")]),
           ("某事＋人＋做＋不成（做不成）",[("照片 姊姊 用LINE傳 不成。","姊姊用LINE傳照片傳不出去。"),("洋蔥 爸爸 買 不成。","爸爸買不到洋蔥。")])],
 slots=[("對話練習一","弟弟生病了，不想上學。媽媽要拿藥給他吃，爸爸要帶他去看醫生，弟弟都搖頭說「不」。",
   [("問：弟弟 讀書 去 想？／弟弟想去上學嗎？","答：他 讀書 去 不。／他不想去上學。"),("弟弟 服藥 想？／弟弟想吃藥嗎？","他 服藥 不。／他不想吃藥。"),("弟弟 去 看醫生 想？／弟弟想去看醫生嗎？","他 去 看醫生 不。／他不想去看醫生。")]),
  ("對話練習二","爸爸早上去買玉米，中午去買漢堡，晚上去買蘋果。很不幸，他都沒買到。",
   [("問：早上 玉米 爸爸 買 有沒有？／早上爸爸有沒有買到玉米？","答：早上 玉米 他 買 不成。／他早上沒買到玉米。"),("中午 漢堡 爸爸 買 有沒有？／中午爸爸有沒有買到漢堡？","中午 漢堡 他 買 不成。／他中午沒買到漢堡。"),("晚上 蘋果 爸爸 買 有沒有？／晚上爸爸有沒有買到蘋果？","晚上 蘋果 他 買 不成。／他晚上沒買到蘋果。")]),
  ("看圖說故事","哥哥感冒發燒，他不想去看醫生，不想吃藥，也不想吃任何食物，心裡只想著到外面玩。",
   [("哥哥 怎麼了？","哥哥 感冒 發燒，身體 不舒服。"),("他 想 做 什麼？","他 吃 不，看醫生 不，玩 想。")])],
 task_title="看醫生",
 cats=[("陪伴的人物",["爸爸","媽媽","哥哥","姊姊","爺爺","奶奶","老師","朋友"]),
  ("開始不舒服的時間",["昨天早上","昨天晚上","今天早上","今天中午","今天下午","剛剛"]),
  ("痛的身體部位",["頭","喉嚨","肚子","牙齒","眼睛","耳朵","鼻子","手","腳"]),
  ("生病的症狀",["有點發燒","不想吃飯","睡不著覺","咳嗽","流鼻水","有點頭暈","想吐","身體不舒服"]),
  ("醫生的評估",["感冒了","喉嚨發炎","肚子不舒服","發炎了","要多休息"]),
  ("醫生的建議",["按時服藥","多喝水","多休息","早點睡覺","在家休息","少說話","多吃水果"]),
  ("藥的用法",["一天一次","一天兩次","一天三次","飯前吃藥","飯後吃藥","睡覺前吃藥","早上晚上吃藥"]),
  ("病人的回應",["謝謝醫生","希望病快點好","會按時服藥","不想吃藥","想回家休息","明天想去上學"]),
  ("回診時間",["明天再來","三天後再來","一星期後再來","不舒服再來","不用回診"])],
 script=[("醫生","你好，請坐。身體 怎麼？","你好，請坐。身體怎麼了？"),
  ("病人","{0} 帶 我 來。{1} 開始，{2} 痛。","{0}帶我來。{1}開始，{2}痛。"),
  ("醫生","還有 什麼 不舒服？","還有哪裡不舒服？"),
  ("病人","我 {3}。","我{3}。"),
  ("醫生","我 幫(你) 檢查。","我幫你檢查一下。"),
  ("病人","醫生，檢查 完，我 擔心 一點點。嚴重 有沒有？","醫生，檢查完，我有點擔心。嚴重嗎？"),
  ("醫生","你 {4}，不嚴重。{5} 要。","你{4}，不嚴重。要{5}。"),
  ("病人","好，我 記得。藥 怎麼 吃？","好，我記得了。藥怎麼吃？"),
  ("醫生","藥 {6}。","藥要{6}。"),
  ("病人","{7}。","{7}。"),
  ("醫生","記得，{8}。","記得，{8}。")],
 extra=[("弟弟 服藥 不","弟弟不想吃藥"),("哥哥 菜 買 不成","哥哥買不到菜"),("我 頭 痛 一點點","我頭有點痛"),("爸爸 帶 我 看醫生","爸爸帶我看醫生"),("服藥 按時 病 痊癒 快","按時吃藥病好得快"),("牠 吃 不 走路 不","牠不想吃也不想走"),("我 睡覺 不成","我睡不著覺"),("希望 牠 痊癒 快","希望牠趕快好"),("媽媽 藥 拿 弟弟 吃","媽媽拿藥給弟弟吃"),("洋蔥 爸爸 買 不成","爸爸買不到洋蔥")],
 culture=("手語視訊服務","許多地方政府及民間機構皆有提供手語視訊服務，使聾人可即時獲得相關的服務。",
  ["手語視訊服務提供什麼樣的服務內容？","什麼情況下，聾人可以申請手語翻譯視訊服務？"])),
dict(n=2,title="帶狗狗看醫生",c1="#e3f0fd",c2="#b7d7f5",ac="#4a86c5",dark="#333876",
 video="1m-rPZZwHLNQLHezeI4PN3Ka4CyOy9Nvb",start=168,times=[178.4,183.2,188.9,196.3,201.2,205.5,208.2,211.4,216.8,219.2],
 lesson=[("動物醫院 我們 到，","我們到了動物醫院，"),("狗 醫生 幫(狗) 檢查。","醫生幫小狗做檢查。"),("狗 發抖，牠 緊張 很，害怕 很。","小狗在發抖，牠很緊張，也很害怕。"),("我 小時候 去 醫院，","我小時候去醫院，"),("醫生 幫(我) 量體溫 檢查，","醫生幫我量體溫，做檢查，"),("(醫生)告訴(我) 服藥 要，","他告訴我要吃藥，"),("我 害怕 一點點，","我有點害怕，"),("再 打針 要，我 害怕 很。","還要打針，我害怕極了。"),("我 現在 長大，","我現在已經長大，"),("去 看醫生 不害怕。","再也不害怕去看醫生了。")],
 vocab=["動物醫院","檢查","發抖","緊張","以前","小時候","量體溫","打針","不害怕","糖果","害怕","擔心","開心","醫院","醫生","服藥","長大"],
 patterns=[("人＋幫某人＋做某事",[("我 幫(你) 打掃。","我幫你打掃。"),("你 幫(我) 洗碗。","你幫我洗碗。")]),
           ("人＋情緒詞＋程度副詞",[("姊姊 擔心 一點點。","姊姊有點擔心。"),("爸爸 緊張 很。","爸爸非常緊張。")])],
 slots=[("對話練習一","弟弟發燒了，身體不舒服，他希望爸爸幫他量體溫。弟弟跟哥哥說：「請你幫我買蘋果。」跟姊姊說：「請你幫我煮水餃。」",
   [("問：弟弟 希望 爸爸 幫(弟弟) 什麼？","答：他 希望 爸爸 幫(他) 量體溫。"),("弟弟 希望 哥哥 幫(弟弟) 什麼？","他 希望 哥哥 幫(他) 買蘋果。"),("弟弟 希望 姊姊 幫(弟弟) 什麼？","他 希望 姊姊 幫(他) 煮水餃。")]),
  ("對話練習二","妹妹很喜歡吃糖果，她最近感冒，聽到要吃藥，她有點害怕，聽到要打針，她非常害怕。",
   [("問：糖果 妹妹 吃 喜歡？","答：糖果 她 吃 喜歡 很。"),("服藥 妹妹 害怕？","服藥 她 害怕 一點點。"),("打針 妹妹 害怕？","打針 她 害怕 很。")]),
  ("看圖說故事","爸爸教弟弟和妹妹盪鞦韆，一開始弟弟有點害怕，妹妹非常害怕，現在他們都學會了，一點都不害怕了。",
   [("一開始 弟弟 妹妹 怎麼？","弟弟 害怕 一點點，妹妹 害怕 很。"),("現在 呢？","現在 他們 不害怕。")])],
 task_title="看病小日記",
 cats=[("誰生病",["我","弟弟","妹妹","哥哥","姊姊","小狗"]),
  ("陪伴的人物",["爸爸","媽媽","哥哥","姊姊","奶奶","老師"]),
  ("去哪裡",["動物醫院","醫院","診所"]),
  ("開始不舒服的時間",["昨天","今天早上","剛剛","前天晚上"]),
  ("身體不舒服",["發燒","咳嗽","頭痛","肚子痛","拉肚子","流鼻水"]),
  ("心情",["害怕一點點","害怕很","緊張很","擔心一點點","不害怕"]),
  ("醫生做的事",["量體溫","檢查","打針","開藥"]),
  ("醫生的叮嚀",["按時服藥","多喝水","多休息","早點睡覺"]),
  ("結尾感覺",["不害怕了","感覺好一點","安心多了","謝謝家人"])],
 script=[("我","今天 {1} 帶 {0} 去 {2}。","今天{1}帶{0}去{2}。"),
  ("醫生","{0} 怎麼了？什麼時候 開始？","{0}怎麼了？什麼時候開始？"),
  ("我","{3} 開始，{0} {4}。{0} {5}。","{3}開始，{0}{4}。{0}{5}。"),
  ("醫生","好，我 幫(你) {6}。","好，我幫你{6}。"),
  ("我","醫生 很溫柔，我 安心 一點點。","醫生很溫柔，我安心一點了。"),
  ("醫生","記得 {7} 要。","記得要{7}。"),
  ("我","好，我 記得。","好，我記得了。"),
  ("醫生","回家 路上 小心，{0} 休息 多 要。","回家路上小心，{0}要多休息。"),
  ("我","回家 路上，我 {8}。希望 {0} 病 痊癒 快。","回家路上，我{8}。希望{0}的病趕快好。"),
  ("醫生","好，下次 見。你 很勇敢！","好，下次見。你很勇敢！")],
 extra=[("我 幫(你) 打掃","我幫你打掃"),("你 幫(我) 洗碗","你幫我洗碗"),("姊姊 擔心 一點點","姊姊有點擔心"),("爸爸 緊張 很","爸爸非常緊張"),("狗 發抖 緊張 很","小狗發抖很緊張"),("我 小時候 害怕 很","我小時候很害怕"),("現在 我 長大 不害怕","現在我長大不害怕"),("醫生 幫(我) 量體溫","醫生幫我量體溫"),("妹妹 糖果 喜歡 很","妹妹很喜歡糖果"),("弟弟 希望 爸爸 幫(他) 量體溫","弟弟希望爸爸幫他量體溫")],
 culture=("手語詞彙的臉部表情","伴隨手語詞彙的臉部表情會影響詞彙的意義，如開心／很開心、擔心／很擔心、害怕／很害怕。",
  ["請說明每組的臉部表情有什麼不一樣？","伴隨這些詞彙的臉部表情，傳達什麼樣的意義？"])),
dict(n=3,title="醫生的叮嚀",c1="#fff3d6",c2="#f3dc9e",ac="#c79a3b",dark="#333876",
 video="1Kw8dtF4p3wby7UI8VwRa3HJ-s0JOTSPj",start=173,times=[183.5,188.5,194.1,196.4,198.7,203.3,207.1,211.9,217.0,220.2],
 lesson=[("狗 最近 拉肚子 常常，","小狗最近常拉肚子，"),("醫生 檢查 完，我們 藥 拿，","醫生檢查完，我們拿了藥，"),("回家 之前，","回家之前，"),("醫生 叮嚀(我們)：","醫生叮嚀我們："),("「狗 食物 注意 要(確定的表情)。」","「一定要注意小狗的食物。」"),("我 記得 以前 拉肚子，","我記得以前拉肚子，"),("媽媽 叮嚀(我) 吃 清淡 要，","媽媽叮嚀我要吃清淡的食物，"),("再 服藥 按時。","還要按時吃藥。"),("我 生病，媽媽 照顧(我)，","我生病，媽媽照顧我，"),("感覺 幸福。","感覺好幸福。")],
 vocab=["拉肚子","叮嚀","要(確定的表情)","記得","清淡","照顧(我)","爺爺","戴口罩","剪頭髮","喝水","帶(物品)"],
 patterns=[("另一人＋某人＋叮嚀(另一人)＋做某事＋要(確定的表情)",[("妹妹 媽媽 叮嚀(妹妹) 剪頭髮 要(確定的表情)。","媽媽叮嚀妹妹一定要剪頭髮。"),("爸爸 媽媽 叮嚀(爸爸) 戴口罩 要(確定的表情)。","媽媽叮嚀爸爸一定要戴口罩。")]),
           ("被照顧者＋照顧者＋照顧(被照顧者)",[("媽媽 爸爸 照顧(媽媽)。","爸爸照顧媽媽。"),("爸爸 媽媽 照顧(爸爸)。","媽媽照顧爸爸。")])],
 slots=[("對話練習一","弟弟和妹妹明天要去動物園，媽媽叮嚀妹妹一定要多喝水，告訴弟弟要記得帶雨傘，奶奶叮嚀他們要記得拍照。",
   [("問：媽媽 叮嚀 妹妹 做 要 什麼？","答：妹妹 她 叮嚀(妹妹) 喝水 多 要(確定的表情)。"),("媽媽 叮嚀 弟弟 帶 要 什麼？","弟弟 她 叮嚀(弟弟) 雨傘 帶 要。"),("奶奶 叮嚀 他們 做 要 什麼？","他們 奶奶 叮嚀(他們) 拍照 記得 要。")]),
  ("對話練習二","爺爺生病了，全家輪流照顧他。早上媽媽照顧爺爺，下午哥哥照顧，晚上爸爸照顧。",
   [("問：早上 爺爺 照顧(爺爺) 誰？","答：早上 他 媽媽 照顧(他)。"),("下午 爺爺 照顧(爺爺) 誰？","下午 他 哥哥 照顧(他)。"),("晚上 爺爺 照顧(爺爺) 誰？","晚上 他 爸爸 照顧(他)。")]),
  ("看圖說故事","我最近發燒和拉肚子，爸爸帶我去看醫生。醫生幫我量體溫和做檢查，叮嚀我一定要注意飲食和按時吃藥。爸爸照顧我，我的病很快就好起來。",
   [("我 怎麼了？","我 發燒 拉肚子。"),("醫生 叮嚀 什麼？","飲食 注意 要，服藥 按時 要。")])],
 task_title="去看病",
 cats=[("誰生病",["我","弟弟","妹妹","爺爺","奶奶","小狗"]),
  ("症狀",["拉肚子","發燒","咳嗽","頭痛","肚子痛"]),
  ("生病時間",["昨天開始","今天早上開始","最近常常","三天了"]),
  ("陪伴的人物",["爸爸","媽媽","哥哥","姊姊","奶奶"]),
  ("醫生的叮嚀",["注意食物","吃清淡","多喝水","戴口罩","多休息"]),
  ("藥怎麼吃",["按時服藥","飯後吃藥","飯前吃藥","睡覺前吃藥"]),
  ("休息多久",["一天","兩天","三天","一個星期"]),
  ("照顧的人",["媽媽","爸爸","哥哥","姊姊","奶奶"]),
  ("感覺",["幸福","好一點","安心","放心多了"])],
 script=[("我","{0} {2}，{1}。","{0}{2}，{1}。"),
  ("醫生","好，我 幫(你) 檢查。","好，我幫你檢查。"),
  ("我","{3} 帶 {0} 去 看醫生，我們 擔心 一點點。","{3}帶{0}去看醫生，我們有點擔心。"),
  ("醫生","你 {4} 要(確定的表情)。","你一定要{4}。"),
  ("我","好，我 記得。藥 怎麼 吃？","好，我記得了。藥怎麼吃？"),
  ("醫生","藥 {5}。休息 {6} 要。","藥要{5}。要休息{6}。"),
  ("我","回家，{7} 照顧({0})。","回家後，{7}照顧{0}。"),
  ("醫生","{7} 照顧({0})，{0} 病 痊癒 快 可以。","{7}照顧{0}，{0}的病可以好得快。"),
  ("我","我 感覺 {8}。希望 {0} 病 痊癒 快。","我感覺{8}。希望{0}的病趕快好。"),
  ("醫生","好，下次 見。{0} 健康 希望。","好，下次見。希望{0}健康。")],
 extra=[("妹妹 媽媽 叮嚀(妹妹) 剪頭髮 要","媽媽叮嚀妹妹剪頭髮"),("爸爸 媽媽 叮嚀(爸爸) 戴口罩 要","媽媽叮嚀爸爸戴口罩"),("媽媽 爸爸 照顧(媽媽)","爸爸照顧媽媽"),("狗 拉肚子 常常","小狗常拉肚子"),("醫生 檢查 完 藥 拿","檢查完拿藥"),("媽媽 叮嚀(我) 吃 清淡","媽媽叮嚀我吃清淡"),("我 生病 媽媽 照顧(我)","我生病媽媽照顧我"),("早上 爺爺 媽媽 照顧(他)","早上媽媽照顧爺爺"),("喝水 多 要","一定要多喝水"),("雨傘 帶 記得 要","要記得帶雨傘")],
 culture=("友善的就醫環境","聾人可以申請手語翻譯員陪同就醫，以協助與醫護人員之間的溝通。",
  ["手語翻譯員如何協助聾人和醫護人員溝通？","如果就醫前沒有申請手語翻譯員陪同，聾人可以如何跟醫護人員溝通？"])),
dict(n=4,title="狗狗不吃藥，怎麼辦？",c1="#ffece0",c2="#f8c39c",ac="#e08a57",dark="#333876",
 video="1griXcbZYKkv7P8L6oWwKPn4ZPkg84C8V",start=183,times=[194.6,199.2,204.4,208.7,214.5,218.6,220.9,226.8,230.8,235.9],
 lesson=[("狗 生病，我 照顧(狗)。","小狗生病了，我來照顧牠。"),("狗 服藥 不，怎麼辦？","小狗不吃藥，該怎麼辦才好？"),("我 以前 生病，力 沒有。","我以前生病的時候，沒有力氣。"),("藥 苦 我 害怕，服藥 不，","我害怕藥的苦味，不想吃藥，"),("我 狗 我們兩個 一樣。","我和小狗一樣。"),("媽媽 告訴(我)，","媽媽跟我說，"),("服藥 完，糖果 一 吃 可以，","吃完藥，可以吃一顆糖果，"),("吃 甜，苦 不會。","吃到甜的，嘴巴就不會苦了。"),("狗 乖，服藥 快，","小狗乖，快吃藥，"),("吃 完，我 餅乾 給(你) 吃，好不好？","吃完藥，我拿餅乾給你吃，好不好？")],
 vocab=["怎麼辦","力","餅乾","好不好","苦","甜","巧克力","學校","放風箏","冰淇淋","吹泡泡"],
 patterns=[("人＋去＋做某事＋好不好？",[("我們 去 盪鞦韆 好不好？","我們去盪鞦韆好不好？"),("我們兩個 去 運動 好不好？","我們兩個去運動好不好？")]),
           ("人＋做某事＋可以？",[("我 游泳 可以？","我可以游泳嗎？"),("妹妹 放風箏 可以？","妹妹可以放風箏嗎？")])],
 slots=[("對話練習一","我中午問爸爸：「我們吃披薩好不好？」問哥哥：「等我回來，我們去跳繩好不好？」跳繩完後再問哥哥：「吃飽飯後，我們去散步好不好？」",
   [("問：我們兩個 去 吃披薩 好不好？","答：好，我們兩個 去 吃披薩。"),("我們兩個 去 跳繩 好不好？","好，我們兩個 去 跳繩。"),("我們兩個 去 散步 好不好？","好，我們兩個 去 散步。")]),
  ("對話練習二","今天星期天，大家一起幫忙打掃，媽媽說：「打掃完，姊姊可以去盪鞦韆，弟弟可以去放風箏，你們可以一起去買冰淇淋。」",
   [("問：打掃 完，姊姊 做 什麼 可以？","答：她 盪鞦韆 可以。"),("打掃 完，弟弟 做 什麼 可以？","他 放風箏 可以。"),("打掃 完，姊姊 弟弟 一起 做 什麼 可以？","他們 買冰淇淋 可以。")]),
  ("看圖說故事","連下了好幾天雨，大家都沒有去戶外玩。天氣終於放晴了，爸爸決定帶小孩去學校吹泡泡、騎腳踏車和玩捉迷藏。",
   [("天氣 怎麼？","雨 下 很多天，今天 晴天。"),("爸爸 帶 小孩 去 做 什麼？","吹泡泡、騎腳踏車、玩捉迷藏。")])],
 task_title="勸某人做某事",
 cats=[("勸說的人",["媽媽","爸爸","哥哥","姊姊","老師","我"]),
  ("被勸的人",["弟弟","妹妹","小狗","哥哥","姊姊"]),
  ("不想做的事",["服藥","打針","去看醫生","睡覺","寫功課"]),
  ("為什麼不想",["怕藥苦","怕痛","怕打針","沒有力氣","想玩","不累"]),
  ("勸說的方法",["慢慢來","深呼吸","我陪你","數一二三","勇敢一點"]),
  ("完成後的獎勵",["糖果","餅乾","巧克力","冰淇淋","貼紙"]),
  ("配什麼喝",["喝水","喝果汁","喝牛奶","喝溫水"]),
  ("完成後去哪裡",["公園","學校","動物園","散步"]),
  ("什麼時候去",["明天","星期六","星期日","下星期"])],
 script=[("勸說者","{1}，{2} 要，好不好？","{1}，要{2}，好不好？"),
  ("被勸者","我 不想。我 {3}。","我不想。我{3}。"),
  ("勸說者","我 知道。{4}，好不好？","我知道。{4}，好不好？"),
  ("被勸者","真的 可以？","真的可以嗎？"),
  ("勸說者","可以。{2} 完，{5} 給(你)，好不好？","可以。{2}完，給你{5}，好不好？"),
  ("被勸者","好，我 試試看。","好，我試試看。"),
  ("勸說者","乖，慢慢來。{6}。","乖，慢慢來。{6}。"),
  ("被勸者","我 做 完 了！","我做完了！"),
  ("勸說者","你 很勇敢！{8} 我們 去 {7}，好不好？","你很勇敢！{8}我們去{7}，好不好？"),
  ("被勸者","好！謝謝 {0}。","好！謝謝{0}。"),
  ("勸說者","記得 休息 多。","記得多休息。")],
 extra=[("我們 去 盪鞦韆 好不好","我們去盪鞦韆好不好"),("我 游泳 可以","我可以游泳嗎"),("妹妹 放風箏 可以","妹妹可以放風箏嗎"),("狗 服藥 不 怎麼辦","小狗不吃藥怎麼辦"),("藥 苦 我 害怕","我怕藥苦"),("服藥 完 糖果 吃 可以","吃完藥可以吃糖果"),("狗 乖 服藥 快","小狗乖快吃藥"),("餅乾 給(你) 吃 好不好","給你餅乾吃好不好"),("打掃 完 姊姊 盪鞦韆 可以","打掃完姊姊可以盪鞦韆"),("我們兩個 去 散步 好不好","我們去散步好不好")],
 culture=("手語翻譯畫面的比例及位置","電視業者提供手語翻譯服務時，應注意手語翻譯畫面的比例和位置，讓聾人可以看清楚畫面的內容，以保障聾人的資訊權。",
  ["手語翻譯畫面的比例和位置有什麼規定？","若畫面太小或位置不對，對聾人的資訊取得會有什麼影響？"])),
dict(n=5,title="狗狗康復了",c1="#e0f8ec",c2="#a9e6c8",ac="#2e9e77",dark="#333876",
 video="1F-4kJB8euZ9jeTZFtChQjZQSmLKEgIaM",start=228,times=[235.3,238.4,242.6,248.2,252.1,260.0,263.6,266.8,273.1,277.0,282.5],
 lesson=[("狗 病 痊癒，","小狗的病痊癒了，"),("現在 吃 喝 能，","現在能吃能喝，"),("(狗)跑來跑去 可以，以前 一樣。","可以跑來跑去，跟以前一樣。"),("狗 生病 期間，","小狗生病的時候，"),("公園 陪(我)去 散步 玩飛盤 沒有辦法，","沒有辦法陪我去公園散步和玩飛盤，"),("我 感覺 無聊。","我感覺好無聊。"),("狗 恢復 健康，","小狗已經恢復健康，"),("現在 公園 牠 陪(我)去 玩 可以。","現在牠可以陪我去公園玩了。"),("我們兩個 追來追去，","我們兩個追來追去，"),("我 照顧(牠)，(牠)照顧(我) 偶爾，","我照顧牠，有時牠照顧我，"),("這 生活 快樂 棒！","這樣的生活好快樂！")],
 vocab=["喝","期間","沒有辦法","無聊","恢復","追來追去","生活","臺北","旅遊","爬山","兒子","女兒","停電","快樂","開心","耳朵","頭","眼睛","喉嚨","手腕","手","肚子","公園","散步","飛盤","健康","痊癒","跑來跑去","陪(我)去"],
 patterns=[("人／動物＋做某事＋沒有辦法",[("弟弟 去 臺北 沒有辦法。","弟弟沒有辦法去臺北。"),("狗 (狗)跑來跑去 沒有辦法。","小狗沒有辦法跑來跑去。")]),
           ("受陪者＋陪人者＋陪(某人)去＋做某事",[("兒子 媽媽 陪(兒子)去 旅遊。","媽媽陪兒子去旅遊。"),("女兒 爸爸 陪(女兒)去 爬山。","爸爸陪女兒去爬山。")])],
 slots=[("對話練習一","今天晚上突然停電了，家裡黑漆漆的，媽媽沒有辦法看電視，哥哥沒有辦法讀書，妹妹沒有辦法畫畫。",
   [("問：今天 晚上 停電，媽媽 做 沒有辦法 什麼？","答：她 電視 欣賞 沒有辦法。"),("今天 晚上 停電，哥哥 做 沒有辦法 什麼？","他 讀書 沒有辦法。"),("今天 晚上 停電，妹妹 做 沒有辦法 什麼？","她 畫畫 沒有辦法。")]),
  ("對話練習二","我們家裡養了三隻小狗，爸爸常常陪黑狗去散步，媽媽常常陪黃狗去游泳，妹妹常常陪白狗去玩飛盤。",
   [("問：狗 黑 爸爸 陪(黑狗)去 做 什麼 常常？","答：狗 黑 爸爸 陪(黑狗)去 散步 常常。"),("狗 黃 媽媽 陪(黃狗)去 做 什麼 常常？","狗 黃 媽媽 陪(黃狗)去 游泳 常常。"),("狗 白 妹妹 陪(白狗)去 做 什麼 常常？","狗 白 妹妹 陪(白狗)去 玩飛盤 常常。")]),
  ("看圖說故事","弟弟常常去公園玩飛盤、跑步和溜滑梯，最近他生病了，沒有辦法做這些事，只能在家裡，多喝水、按時吃藥和睡覺。",
   [("弟弟 以前 喜歡 做 什麼？","公園 玩飛盤、跑步、溜滑梯。"),("現在 呢？","生病，玩 沒有辦法，家 休息。")])],
 task_title="停電的時候",
 cats=[("狀況",["停電","下雨","生病","太熱","太冷"]),
  ("陪伴人物",["媽媽","爸爸","哥哥","姊姊","奶奶","朋友"]),
  ("活動地點",["家裡","公園","學校"]),
  ("沒有辦法做的事",["看電視","讀書","畫畫","玩飛盤","散步","游泳"]),
  ("可以做的事",["聊天","玩遊戲","說故事","唱歌","休息","喝水"]),
  ("心情",["無聊","開心","快樂","安心","一點點害怕"]),
  ("明天計畫",["去公園玩","去爬山","去旅遊","去散步","在家休息"]),
  ("結尾回應",["謝謝陪我","明天見","希望快點好"]),
  ("時間",["今天晚上","星期六晚上","剛剛"])],
 script=[("我","{8}，{0} 了。我 在 {2}，{3} 沒有辦法。","{8}，{0}了。我在{2}，沒有辦法{3}。"),
  ("陪伴者","沒關係，{1} 陪(你)。","沒關係，{1}陪你。"),
  ("我","我們 {4} 可以，好不好？","我們可以{4}，好不好？"),
  ("陪伴者","好，我們 一起 {4}。","好，我們一起{4}。"),
  ("我","我 感覺 {5}。","我感覺{5}。"),
  ("陪伴者","明天 我們 {6}，好不好？","明天我們{6}，好不好？"),
  ("我","好！我 希望 明天 快 來。","好！我希望明天快來。"),
  ("陪伴者","記得 早點 睡覺。","記得早點睡覺。"),
  ("我","{7}。","{7}。"),
  ("陪伴者","好好 休息，明天 精神 好。","好好休息，明天精神好。"),
  ("我","這 生活 快樂 棒！","這樣的生活好快樂！")],
 extra=[("弟弟 去 臺北 沒有辦法","弟弟沒辦法去臺北"),("狗 跑來跑去 沒有辦法","小狗沒辦法跑來跑去"),("兒子 媽媽 陪(兒子)去 旅遊","媽媽陪兒子去旅遊"),("女兒 爸爸 陪(女兒)去 爬山","爸爸陪女兒去爬山"),("狗 病 痊癒","小狗病好了"),("現在 吃 喝 能","現在能吃能喝"),("我 感覺 無聊","我覺得無聊"),("我們兩個 追來追去","我們追來追去"),("媽媽 電視 欣賞 沒有辦法","媽媽沒辦法看電視"),("生活 快樂 棒","生活好快樂")],
 culture=("身體部位的手語表達方式","耳朵、頭、眼睛、喉嚨、手腕、手、肚子等身體部位皆有相同的表達策略。",
  ["臺灣手語如何表達身體部位的名稱？","如果某個身體部位疼痛，臺灣手語會如何表達？"])),
]

# ---- 任務卡邏輯相容規則：隨機/點選後自動調整不合邏輯的組合 ----
# A(i, iv, j, jv): 第 i 類選到 iv 其中之一時，第 j 類只能選 jv 其中之一
# NEQ(a, b): 第 a、b 類不能選到同一個詞（例如生病的人不能同時是陪伴/照顧的人）
def A(i,iv,j,jv): return {"t":"allow","i":i,"iv":iv if isinstance(iv,list) else [iv],"j":j,"jv":jv}
def NEQ(a,b): return {"t":"neq","c":[a,b]}

RULES={
 # U1 看醫生: 部位/症狀 -> 醫生評估 -> 建議; 在家休息就不能明天想去上學
 1:[A(2,"頭",4,["感冒了","要多休息"]),A(2,"喉嚨",4,["喉嚨發炎","感冒了","要多休息"]),
    A(2,"肚子",4,["肚子不舒服","要多休息"]),A(2,["牙齒","眼睛","耳朵","手","腳"],4,["發炎了","要多休息"]),
    A(2,"鼻子",4,["感冒了","發炎了","要多休息"]),
    A(3,"有點發燒",4,["感冒了","喉嚨發炎","要多休息"]),
    A(3,"不想吃飯",4,["肚子不舒服","感冒了","發炎了","要多休息"]),
    A(3,"睡不著覺",4,["要多休息","感冒了","發炎了"]),
    A(3,"咳嗽",4,["感冒了","喉嚨發炎","要多休息"]),
    A(3,"流鼻水",4,["感冒了","喉嚨發炎","要多休息"]),
    A(3,"有點頭暈",4,["感冒了","要多休息"]),
    A(3,"想吐",4,["肚子不舒服","要多休息","感冒了"]),
    A(3,"身體不舒服",4,["感冒了","喉嚨發炎","肚子不舒服","發炎了","要多休息"]),
    A(4,"感冒了",5,["按時服藥","多喝水","多休息","早點睡覺","在家休息","多吃水果"]),
    A(4,"喉嚨發炎",5,["按時服藥","多喝水","多休息","少說話","早點睡覺"]),
    A(4,"肚子不舒服",5,["按時服藥","多喝水","多休息","在家休息"]),
    A(4,"發炎了",5,["按時服藥","多休息","在家休息"]),
    A(4,"要多休息",5,["多休息","早點睡覺","在家休息","多喝水"]),
    A(5,"在家休息",7,["謝謝醫生","希望病快點好","會按時服藥","不想吃藥","想回家休息"])],
 # U2 看病小日記: 小狗只能去動物醫院、人不能去動物醫院; 生病的人!=陪伴的人; 不害怕就不用說不害怕了
 2:[A(0,"小狗",2,["動物醫院"]),A(0,["我","弟弟","妹妹","哥哥","姊姊"],2,["醫院","診所"]),
    NEQ(0,1),
    A(5,"不害怕",8,["感覺好一點","安心多了","謝謝家人"])],
 # U3 去看病: 症狀->叮嚀; 小狗不能戴口罩; 生病的人!=陪伴/照顧的人
 3:[A(1,["拉肚子","肚子痛"],4,["注意食物","吃清淡","多喝水","多休息"]),
    A(1,"發燒",4,["多喝水","多休息","戴口罩"]),
    A(1,"咳嗽",4,["戴口罩","多喝水","多休息"]),
    A(1,"頭痛",4,["多休息","多喝水"]),
    A(0,"小狗",4,["注意食物","吃清淡","多喝水","多休息"]),
    NEQ(0,3),NEQ(0,7)],
 # U4 勸某人做某事: 不想做的事->為什麼不想; 小狗只能服藥/打針/看醫生、獎勵只能餅乾、只能喝水;
 #    勸說者!=被勸者; 去學校不能星期六/日
 4:[A(2,"服藥",3,["怕藥苦","沒有力氣","想玩"]),
    A(2,"打針",3,["怕痛","怕打針","沒有力氣"]),
    A(2,"去看醫生",3,["怕痛","怕打針","沒有力氣","想玩"]),
    A(2,"睡覺",3,["想玩","不累"]),
    A(2,"寫功課",3,["沒有力氣","想玩"]),
    A(1,"小狗",2,["服藥","打針","去看醫生"]),
    A(1,"小狗",5,["餅乾"]),
    A(1,"小狗",6,["喝水","喝溫水"]),
    NEQ(0,1),
    A(7,"學校",8,["明天","下星期"])],
 # U5 停電的時候: 狀況決定地點/沒有辦法做的事/可以做的事/心情/明天計畫/結尾
 #    下雨不能玩飛盤散步游泳; 生病只能在家、明天在家休息; 太熱不能散步玩飛盤(游泳可以,所以不在清單);
 #    太冷不能游泳; 停電在家/學校不能看電視讀書畫畫
 5:[A(0,"停電",2,["家裡","學校"]),A(0,"停電",3,["看電視","讀書","畫畫"]),
    A(0,"停電",4,["聊天","說故事","唱歌","休息"]),
    A(0,"停電",5,["無聊","一點點害怕","安心"]),
    A(0,"停電",7,["謝謝陪我","明天見"]),
    A(0,"下雨",2,["家裡","學校"]),A(0,"下雨",3,["玩飛盤","散步","游泳"]),
    A(0,"下雨",5,["無聊","安心","開心"]),
    A(0,"下雨",7,["謝謝陪我","明天見"]),
    A(0,"生病",2,["家裡"]),A(0,"生病",3,["玩飛盤","散步","游泳"]),
    A(0,"生病",4,["休息","喝水","聊天","說故事"]),
    A(0,"生病",5,["無聊","安心"]),
    A(0,"生病",6,["在家休息"]),
    A(0,"生病",7,["謝謝陪我","希望快點好"]),
    A(0,"太熱",3,["散步","玩飛盤"]),
    A(0,"太熱",4,["休息","喝水","聊天","玩遊戲"]),
    A(0,"太熱",5,["無聊","安心","開心"]),
    A(0,"太熱",7,["謝謝陪我","明天見"]),
    A(0,"太冷",3,["游泳","散步","玩飛盤"]),
    A(0,"太冷",5,["無聊","安心","開心","快樂"]),
    A(0,"太冷",7,["謝謝陪我","明天見"])],
}

CSS=""":root{--title:28px;--c1:%(c1)s;--c2:%(c2)s;--ac:%(ac)s;--dark:%(dark)s;--muted:%(muted)s;--sub:%(sub)s;--cf1:%(cf1)s;--cf2:%(cf2)s;--cf3:%(cf3)s;--cf4:%(cf4)s;--cf5:%(cf5)s;--accent:%(accent)s;--ink:%(ink)s;--dim:%(dim)s;--line:%(line)s;--surface:%(surface)s;--lav:%(lav)s;--lavsoft:%(lavsoft)s;--accentmid:%(accentmid)s;--accentsoft:%(accentsoft)s;--mint:%(mint)s;--mintsoft:%(mintsoft)s;--butter:%(butter)s;--buttersoft:%(buttersoft)s;--shadow:%(shadow)s;--bodybg:%(bodybg)s}
*{box-sizing:border-box}.room-badge{display:inline-block;max-width:min(78vw,420px);overflow:hidden;text-overflow:ellipsis;white-space:nowrap;margin-left:8px;padding:3px 12px;border-radius:999px;background:var(--accent);color:#fff;font-size:12.5px;font-weight:700;letter-spacing:.08em;vertical-align:middle}body{margin:0;font-family:"Noto Sans TC","PingFang TC","Microsoft JhengHei",sans-serif;background:linear-gradient(160deg,var(--c1),#fff 55%%,var(--c2));color:#333;min-height:100vh}
header{padding:18px 16px 10px;text-align:center}.hero{max-width:980px;margin:0 auto;border-radius:28px;overflow:hidden;box-shadow:0 10px 30px rgba(0,0,0,.10);border:3px solid #fff}.hero img{display:block;width:100%%;height:auto}h1{margin:6px 0;color:var(--dark);font-size:clamp(24px,5vw,38px)}
.badge{display:inline-block;background:#fff;border:2px solid var(--ac);color:var(--dark);border-radius:999px;padding:2px 14px;font-weight:700}
nav{position:sticky;top:0;z-index:50;background:rgba(255,255,255,.92);backdrop-filter:blur(6px);display:flex;gap:8px;overflow-x:auto;padding:10px 12px;border-bottom:2px solid var(--c2)}
nav a{flex:0 0 auto;text-decoration:none;color:var(--dark);background:var(--c1);border:1.5px solid var(--ac);padding:6px 14px;border-radius:999px;font-weight:700;font-size:15px}
nav a.home{background:var(--c2);color:var(--dark);border-color:var(--ac)}
main{max-width:980px;margin:0 auto;padding:14px 14px 60px}
section{background:rgba(255,255,255,.88);border-radius:20px;padding:20px;margin:18px 0;box-shadow:0 4px 18px rgba(0,0,0,.06)}
h2{color:var(--dark);margin:0 0 12px;font-size:var(--title);line-height:1.35}h3{color:var(--dark);font-size:var(--title);line-height:1.35}
.task-head{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;margin-bottom:12px}.task-head h2{margin:0}.task-btns{display:flex;flex-wrap:wrap;align-items:center;margin-left:auto}
button{font:inherit;cursor:pointer;border:1.5px solid var(--ac);background:#fff;color:var(--dark);border-radius:999px;padding:7px 16px;font-weight:700;margin:3px}
button.primary{background:var(--c2);color:var(--dark);border-color:var(--ac);box-shadow:inset 0 0 0 1px var(--ac)}button.sel{background:var(--c2);color:var(--dark);border-color:var(--ac);box-shadow:inset 0 0 0 1px var(--ac)}
button:disabled{opacity:.45;cursor:default}
.vwrap{position:relative;width:100%%;aspect-ratio:4/3;overflow:hidden;border-radius:16px;background:#000}
.vwrap iframe{position:absolute;top:0;left:0;width:300%%;height:300%%;border:0;transform:scale(.3333);transform-origin:top left}
.vph{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;color:var(--dark);background:linear-gradient(140deg,var(--c2),var(--c1));font-size:20px;font-weight:700;text-align:center;padding:20px}
.sent{display:flex;gap:10px;align-items:flex-start;padding:10px 12px;border-radius:14px;margin:6px 0;background:var(--c1)}
/* 語序多重空格保留顯示（2026-12-22）：老師打 3 個空格就顯示 3 個 */
.sent .g,.sent .z,.patex .g,.patex .z,.qa .g,.qa .z,.slotdesc,.line .g,.line .z,#pop .ex .g,#pop .ex .z,.task-card .gloss .g,.task-card .gloss .t,.script-line .g,.script-line .t,.pathead,#qZh,#orderMsg,.task-card h3,.task-card .body,.task-card .hint-line,.discuss-q,.discuss-src,.culture-card h3,.culture-card p,.culture-card .qs li,.cat,.card .w,#popword,.station-name{white-space:pre-wrap}
.sent .g{font-size:20px;font-weight:700;color:var(--dark)}.sent .z{color:var(--sub);margin-top:2px}
.sent button{flex:0 0 auto}.hidezh .z{display:none}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(130px,1fr));gap:12px}
.card{background:#fff;border:2px solid var(--c2);border-radius:16px;padding:10px;text-align:center;cursor:pointer}
.card img{width:100%%;aspect-ratio:1;object-fit:contain;border-radius:10px;background:var(--c1)}
.card .w{font-weight:800;color:var(--dark);font-size:18px;margin-top:6px}.card .noimg{aspect-ratio:1;display:flex;align-items:center;justify-content:center;color:var(--muted);background:var(--c1);border-radius:10px}
.chips button.sel{background:var(--c2);color:var(--dark);border-color:var(--ac);box-shadow:inset 0 0 0 1px var(--ac)}
.qa{background:var(--c1);border-radius:18px;padding:18px 20px;margin:0}
.qa .q .g{font-size:clamp(26px,3.8vw,36px);font-weight:800;color:var(--dark);line-height:1.55}
.qa .q .z{font-size:clamp(17px,2.2vw,20px);font-weight:600;color:var(--sub);line-height:1.5;margin-top:4px}
.qa .a{display:none;margin-top:12px}
.qa .a .g{font-size:clamp(24px,3.2vw,32px);font-weight:800;color:var(--dark);line-height:1.55}
.qa .a .z{font-size:clamp(16px,2vw,19px);font-weight:600;color:var(--sub);line-height:1.5;margin-top:4px}
.qtools{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 10px}.qtools button{font-size:16px;padding:7px 18px;margin:0}
.qa button{font-size:19px;padding:9px 26px;margin:14px 0 0}
.slothead{font-size:var(--title);margin:18px 0 6px}
.slotdesc{font-size:clamp(18px,2.5vw,21px);line-height:1.6;margin:0 0 12px}
.slotwrap{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:18px;align-items:start}
.slotimgcol{position:sticky;top:64px;min-width:0}
.slotqcol{min-width:0}
.qcount{font-size:20px;font-weight:800;color:var(--dark);margin:2px 0 10px}
.qnav{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-top:14px}
.qnav button{font-size:18px;padding:9px 20px;margin:0}
.qnav .qnum{padding:9px 16px}
.imgtools{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-top:12px}.imgbtn{display:inline-block;cursor:pointer;padding:10px 24px;border:2px solid var(--ac);border-radius:999px;background:var(--c2);color:var(--dark);font-weight:800;font-size:18px}.imgbtn:hover{filter:brightness(1.05)}
@media (max-width:760px){.slotwrap{grid-template-columns:1fr;gap:12px}.slotimgcol{position:static}.slotimg{max-height:none}.qa{padding:14px 16px}.qnav button{font-size:17px;padding:8px 16px}}
.patbtns{margin:4px 0 6px}.patbtns button{font-size:20px;padding:10px 28px}
.pathead{font-size:var(--title);line-height:1.45;color:var(--dark);margin:16px 0 12px}
.patex{background:var(--c1);border-radius:18px;padding:18px 22px;margin:12px 0}
.patex .g{font-size:clamp(26px,4vw,36px);font-weight:800;color:var(--dark);line-height:1.5}
.patex .z{font-size:clamp(20px,3vw,26px);color:var(--sub);margin-top:6px;line-height:1.5}
.slotimg{width:100%%;height:auto;max-height:none;object-fit:contain;border-radius:16px;cursor:zoom-in;background:transparent;display:block}
.slotimgcol .empty{margin:0}
.empty{border:2px dashed var(--ac);border-radius:16px;padding:26px;text-align:center;color:var(--muted);margin:10px 0;background:#fff}
button.tok{font-size:19px;padding:9px 20px;margin:4px;border-radius:999px;border:1.5px solid var(--c2);background:linear-gradient(180deg,#fff,var(--c1));color:var(--dark);box-shadow:0 3px 10px var(--c1),inset 0 1px 0 #fff;transition:transform .15s,box-shadow .15s,background .15s,border-color .15s}button.tok:hover{transform:translateY(-1px);border-color:var(--ac);background:linear-gradient(180deg,#fff,var(--c2));box-shadow:0 5px 14px var(--c2)}button.tok:active{transform:translateY(0);box-shadow:0 2px 6px var(--c2)}#ansBox button.tok{background:linear-gradient(180deg,var(--c1),var(--c2));border-color:var(--ac)}button.tok.used{opacity:.3}button.tok.right{background:%(rightbg)s;color:var(--dark);border-color:var(--ac);box-shadow:inset 0 0 0 1.5px var(--ac);font-weight:800}button.tok.wrong{background:#fff;color:var(--muted);border-style:dashed;opacity:.6;text-decoration:line-through}
.ansbox{min-height:62px;border:2px dashed var(--c2);border-radius:20px;padding:10px;margin:10px 0;background:linear-gradient(180deg,#fff,var(--c1));display:flex;flex-wrap:wrap;align-items:center;gap:2px}#tokBox{display:flex;flex-wrap:wrap;gap:2px;margin:6px 0}
.ordedit{background:var(--c1);border:2px solid var(--c2);border-radius:16px;padding:14px;margin:10px 0}
.ordedit label{display:block;font-weight:800;color:var(--dark);margin:8px 0 4px}
.ordedit input[type=text]{width:100%%;box-sizing:border-box;font:inherit;padding:8px 10px;border-radius:10px;border:1.5px solid var(--c2);background:#fff;color:var(--dark)}
.ordtoks{display:flex;flex-wrap:wrap;gap:8px;margin:6px 0}
.ordtok{display:flex;align-items:center;gap:2px;background:#fff;border:1.5px solid var(--ac);border-radius:999px;padding:3px 6px}
.ordtok input{width:76px;border:0;background:transparent;font:inherit;font-weight:700;color:var(--dark);text-align:center;padding:3px 0}
.ordtok button{padding:3px 8px;font-size:14px}
.ordadd{display:flex;gap:8px;flex-wrap:wrap;margin:8px 0}.ordadd input{flex:1;min-width:140px}
.vocrows{display:flex;flex-wrap:wrap;gap:8px;margin:6px 0}
.vocrow{display:flex;align-items:center;gap:2px;background:#fff;border:1.5px solid var(--ac);border-radius:999px;padding:3px 6px}
.vocrow input{width:112px;border:0;background:transparent;font:inherit;font-weight:700;color:var(--dark);text-align:center;padding:3px 0}
.vocrow button{padding:3px 8px;font-size:14px}
.line{display:flex;gap:10px;padding:9px 12px;background:var(--c1);border-radius:14px;margin:6px 0;align-items:flex-start}
.role{flex:0 0 auto;background:var(--c2);color:var(--dark);border-radius:999px;padding:2px 12px;font-weight:700;font-size:14px}
.line .g{font-weight:700;color:var(--dark);font-size:18px}.line .z{color:var(--sub)}
.line.r0{background:%(r0bg)s;border-left:4px solid %(r0bd)s}.line.r0 .role{background:%(r0badge)s;color:%(r0badgetx)s}.line.r0 .g{color:%(r0g)s}.line.r0 .z{color:%(r0z)s}
.line.r1{background:%(r1bg)s;border-left:4px solid %(r1bd)s}.line.r1 .role{background:%(r1badge)s;color:%(r1badgetx)s}.line.r1 .g{color:%(r1g)s}.line.r1 .z{color:%(r1z)s}
.line.r2{background:%(r2bg)s;border-left:4px solid %(r2bd)s}.line.r2 .role{background:%(r2badge)s;color:%(r2badgetx)s}.line.r2 .g{color:%(r2g)s}.line.r2 .z{color:%(r2z)s}
.line.r3{background:%(r3bg)s;border-left:4px solid %(r3bd)s}.line.r3 .role{background:%(r3badge)s;color:%(r3badgetx)s}.line.r3 .g{color:%(r3g)s}.line.r3 .z{color:%(r3z)s}
.line.r4{background:%(r4bg)s;border-left:4px solid %(r4bd)s}.line.r4 .role{background:%(r4badge)s;color:%(r4badgetx)s}.line.r4 .g{color:%(r4g)s}.line.r4 .z{color:%(r4z)s}
.rolelegend{display:flex;gap:8px;flex-wrap:wrap;margin:4px 0 10px}.rolelegend .line{margin:0;padding:4px 10px}
.line input{width:100%%;font:inherit;padding:6px;border-radius:8px;border:1px solid var(--c2);margin:2px 0}
.cat{margin:10px 0}.cat b{color:var(--dark)}
details{background:#fff;border:2px solid var(--c2);border-radius:16px;padding:12px 16px;margin:12px 0}
summary{cursor:pointer;font-weight:800;color:var(--dark);font-size:18px}
#lb{position:fixed;inset:0;background:rgba(34,28,41,.45);backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);display:none;align-items:center;justify-content:center;z-index:99;flex-direction:column}
#lb img{max-width:94vw;max-height:84vh;border-radius:12px;box-shadow:0 24px 70px rgba(34,28,41,.45)}#lb .cap{color:#fff;font-size:22px;font-weight:800;margin-top:10px}
.confetti{position:fixed;top:-12px;width:10px;height:16px;z-index:98;pointer-events:none;animation:fall 1.2s ease-in forwards}
@keyframes fall{to{transform:translateY(105vh) rotate(720deg);opacity:.7}}
footer{text-align:center;padding:20px}footer a{color:var(--dark);font-weight:800}
.small{color:var(--muted);font-size:14px}
span.tok{cursor:pointer;border-radius:7px;padding:1px 3px}span.tok:hover,span.tok:active{background:#fff;box-shadow:inset 0 -2px 0 var(--ac)}
#pop{position:fixed;inset:0;background:rgba(34,28,41,.45);backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);display:none;place-items:center;z-index:100;padding:20px}
#pop .box{background:#fff;border-radius:24px;padding:24px;max-width:760px;width:100%%;max-height:96vh;max-height:96dvh;overflow-y:auto;scrollbar-width:none;-ms-overflow-style:none;box-sizing:border-box;text-align:center;position:relative;box-shadow:0 24px 70px %(popshadow)s}
#pop .box::-webkit-scrollbar{display:none;width:0;height:0}
#pop .badge2{display:inline-block;background:var(--c1);color:var(--dark);border-radius:999px;padding:5px 16px;font-size:15px;font-weight:700}
#pop .word{font-size:40px;font-weight:800;margin:10px 0 14px;color:var(--dark);line-height:1.2}
#pop img{display:block;margin:0 auto;width:100%%;height:min(54dvh,calc(94dvh - 300px));max-height:min(54dvh,calc(94dvh - 300px));object-fit:contain;background:transparent;border-radius:16px}
#pop .noimg{padding:72px 0;color:var(--muted);font-size:22px;background:var(--c1);border-radius:16px}
#pop .ex{margin-top:12px;background:var(--c1);border-radius:16px;padding:14px 18px;text-align:left}
#pop .ex .lab{font-size:15px;font-weight:800;color:var(--ac)}
#pop .ex .g{font-size:24px;font-weight:700;color:var(--dark);margin-top:4px;line-height:1.45}
#pop .ex .z{font-size:19px;color:#555;margin-top:4px;line-height:1.5}
#pop .exhead{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
#pop .exhead .lab{margin-right:auto}
#pop .exhead button{height:36px;padding:0 14px;font-size:14px;font-weight:700;display:inline-flex;align-items:center;justify-content:center;margin:0}
#pop .exedit{margin-top:10px}
#pop .exedit label{display:block;font-weight:800;color:var(--dark);margin:8px 0 4px;font-size:14px}
#pop .exedit input[type=text]{width:100%%;box-sizing:border-box;font:inherit;font-size:17px;padding:9px 11px;border-radius:10px;border:1.5px solid var(--c2);background:#fff;color:var(--dark)}
#pop .exmsg{margin-top:8px}
#pop .popnav{position:sticky;bottom:-1px;display:flex;align-items:center;justify-content:space-between;gap:10px;margin-top:14px;padding:10px 2px 2px;background:#fff}
#pop .popnav button{min-height:46px;padding:8px 20px;border-radius:999px;font-size:17px;font-weight:800;margin:0;flex:1;max-width:210px}
#pop .popcount{color:var(--muted);font-size:14px;font-weight:700;white-space:nowrap}
#pop .x{position:absolute;top:12px;right:12px;width:44px;height:44px;padding:0;margin:0;border-radius:50%%;font-size:22px;line-height:1}.score{font-weight:800;color:var(--dark);font-size:18px}.ordmeta{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-left:auto}.ordmeta .score,#qTitle{background:var(--c1);border:1.5px solid var(--c2);border-radius:999px;padding:5px 16px;font-weight:800;color:var(--dark);font-size:18px;margin:0;line-height:1.4;white-space:nowrap}#order .task-btns{margin-left:0}
@media (max-width:640px){
main{padding:10px 10px 48px}
section{padding:16px 14px;margin:14px 0}
:root{--title:24px}
nav{gap:6px;padding:8px 10px}nav a{padding:5px 11px;font-size:14px}
button{padding:6px 12px;font-size:15px}
.imgbtn{font-size:17px;padding:9px 22px}
.patbtns button{font-size:18px;padding:8px 22px}.patex{padding:14px 16px}
.sent{gap:8px;padding:9px 10px}
.sent .g{font-size:18px;line-height:1.45}.sent .g .tok{font-size:18px}.sent .z{font-size:15px;line-height:1.45}
.sent button{padding:4px 10px;font-size:13px;line-height:1.3;margin:0;white-space:nowrap}
.line{gap:8px;padding:8px 10px}.line .g{font-size:17px}.role{padding:2px 9px;font-size:13px}
button.tok{font-size:17px;padding:7px 14px}
.vocrow input{width:88px}
#pop{padding:10px}
#pop .box{padding:10px;border-radius:20px;max-height:94dvh}
#pop .badge2{font-size:14px;padding:4px 14px}
#pop .word{font-size:32px;margin:6px 0 8px}
#pop img{height:min(46dvh,calc(94dvh - 310px));max-height:min(46dvh,calc(94dvh - 310px))}
#pop .noimg{padding:56px 0;font-size:20px}
#pop .ex{padding:12px 14px}
#pop .ex .g{font-size:21px}
#pop .ex .z{font-size:17px}
#pop .x{top:10px;right:10px;width:42px;height:42px;font-size:20px}
#pop .popnav{gap:8px;padding-top:8px}#pop .popnav button{min-height:44px;padding:7px 10px;font-size:16px}
}
/* ===== Muse 版設計移植（2026-12-22）：hero 卡片/襯線標題/區塊標籤/白卡片/粉嫩色票 ===== */
:root{--serif:"Noto Serif TC","Songti TC",serif;--sans:"Noto Sans TC","PingFang TC","Microsoft JhengHei",sans-serif}
html{scroll-behavior:smooth}
body{background:var(--bodybg);background-attachment:fixed;color:var(--ink);font-family:var(--sans);line-height:1.65;font-size:16px}
h1,h2,h3,.slothead,.pathead,.card .w{font-family:var(--serif)}
.portal-bar{max-width:880px;margin:14px auto 0;padding:0 16px}
.portal-back{display:inline-flex;align-items:center;min-height:44px;padding:8px 20px;border-radius:999px;background:var(--accent);color:#fff;font-size:15.5px;font-weight:700;text-decoration:none;box-shadow:var(--shadow)}
.portal-back:hover{filter:brightness(1.06)}
header{padding:0;text-align:left}
.hero-wrap{max-width:880px;margin:14px auto 0;padding:0 16px}
.hero{max-width:none;margin:0;border-radius:22px;overflow:hidden;box-shadow:var(--shadow);border:1px solid var(--line)}
.hero img{aspect-ratio:2288/1088;object-fit:cover}
.hero-card{margin:14px 0 0;position:relative;background:var(--surface);border:1px solid var(--line);border-radius:18px;box-shadow:var(--shadow);padding:18px 20px 16px;text-align:left}
.hero-tag{display:inline-block;font-size:12.5px;letter-spacing:.14em;color:var(--accent);background:var(--lavsoft);border-radius:999px;padding:3px 12px;font-weight:700}
.hero-card h1{font-size:clamp(26px,6vw,38px);font-weight:900;margin:8px 0 4px;color:var(--ink);line-height:1.35}
.hero-card .sub{color:var(--dim);font-size:15px;margin:0}
.hero-meta{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
.hero-meta span{font-size:13px;background:var(--accentsoft);border:1px solid var(--accentmid);color:var(--ink);border-radius:999px;padding:3px 12px}
.hero-meta span:nth-child(2){background:var(--mintsoft);border-color:var(--mint)}
.hero-meta span:nth-child(3){background:var(--buttersoft);border-color:var(--butter)}
.hero-meta span:nth-child(4){background:var(--lavsoft);border-color:var(--lav)}
.badge{background:var(--lavsoft);border:1px solid var(--line);color:var(--accent);font-size:13px;letter-spacing:.1em;padding:4px 14px}
nav{background:color-mix(in srgb,var(--surface) 88%%,transparent);backdrop-filter:blur(10px);border-bottom:1px solid var(--line);margin-top:18px;padding:8px max(16px,calc((100%% - 880px)/2));gap:6px;flex-wrap:wrap;overflow-x:visible}
nav a{color:var(--ink);font-size:14px;font-weight:500;padding:6px 14px;border:1px solid var(--line);background:var(--surface);min-height:36px;display:inline-flex;align-items:center;justify-content:center;text-align:center}
nav a:hover{background:var(--lavsoft)}
nav a.home{background:var(--accent);border-color:var(--accent);color:#fff;font-weight:700}
nav a.home:hover{background:var(--accent);filter:brightness(1.06)}
main{max-width:880px;padding:0 16px 64px}
main.wide{max-width:1080px}
section{background:none;border-radius:0;padding:0;margin:40px 0 0;box-shadow:none;scroll-margin-top:76px}
.sec-head{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap;margin-bottom:6px}
.sec-head h2,h2{font-size:clamp(21px,4.6vw,27px);font-weight:900;color:var(--ink);margin:0}
.sec-head .en{font-size:12.5px;letter-spacing:.18em;color:var(--dim);text-transform:uppercase;font-weight:700}
.sec-desc{color:var(--dim);font-size:14.5px;margin:0 0 16px;line-height:1.75}
h3{color:var(--ink)}
.task-head{margin-bottom:6px}
button{border:1px solid var(--line);background:var(--surface);color:var(--ink);padding:6px 16px;font-size:13.5px;font-weight:500;min-height:36px;transition:background .18s,border-color .18s}
button:hover{background:var(--lavsoft)}
button.primary,button.sel,.chips button.sel{background:var(--accent);border-color:var(--accent);color:#fff;font-weight:700;box-shadow:var(--shadow)}
button.primary:hover{filter:brightness(1.06);background:var(--accent)}
.patbtns button,.qnav button,.qtools button,.qa button{font-weight:700}
.vwrap{border-radius:18px;border:1px solid var(--line);box-shadow:var(--shadow);background:linear-gradient(135deg,var(--lavsoft),var(--accentsoft))}
.vph{background:linear-gradient(135deg,var(--lavsoft),var(--accentsoft));color:var(--ink);font-family:var(--serif)}
.sent{background:#fff;border:1px solid var(--line);border-radius:16px;padding:14px 16px 12px;margin:0 0 10px;box-shadow:0 2px 10px rgba(76,82,97,.07)}
.sent:hover{border-color:color-mix(in srgb,var(--lav) 48%%,#fff)}
.sent .g{color:var(--ink);line-height:1.9}
.sent .z{color:var(--dim);font-size:16px;margin-top:9px}
.sent input{width:100%%;box-sizing:border-box;font:inherit;padding:7px 10px;border-radius:10px;border:1.5px solid var(--line);background:#fff;color:var(--ink);margin:2px 0}
span.tok{background:color-mix(in srgb,var(--lavsoft) 38%%,#fff);border:1px solid color-mix(in srgb,var(--lav) 26%%,#fff);color:color-mix(in srgb,var(--ink) 90%%,#fff);border-radius:9px;padding:3px 11px;font-weight:700;letter-spacing:.04em;line-height:1.5}
span.tok:hover,span.tok:active{background:color-mix(in srgb,var(--butter) 42%%,#fff);border-color:color-mix(in srgb,var(--lav) 45%%,#fff);box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--lav) 35%%,#fff)}
/* 課文色框整詞換行（2026-12-24）：詞彙不可在行尾被切開，影片鈕獨立保留空間 */
.sent{min-width:0}
.sent>div:first-child{flex:1 1 auto;min-width:0}
.sent>button{flex:0 0 auto;align-self:flex-start;white-space:nowrap}
.sent .g{display:flex;flex-wrap:wrap;align-items:center;gap:7px 8px;white-space:normal;line-height:1.5;overflow:visible}
.sent .g .tok{display:inline-flex;align-items:center;flex:0 1 auto;min-width:0;max-width:100%%;box-sizing:border-box;white-space:nowrap;word-break:keep-all;overflow-wrap:normal}
.sent .g .pause{flex:0 0 auto}
@media(max-width:640px){.sent .g{gap:6px 7px}.sent .g .tok{padding:3px 9px;white-space:normal;overflow-wrap:break-word}}
/* 課文句子彈窗（2026-12-24）：點句子放大，上一句/下一句切換，詞彙彈窗在上層 */
.sent-click{cursor:pointer}
#sentPop{position:fixed;inset:0;background:rgba(34,28,41,.45);backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);display:none;place-items:center;z-index:90;padding:16px}
#sentPop .box{background:#fff;border-radius:24px;padding:26px 28px 18px;max-width:860px;width:100%%;max-height:94dvh;overflow-y:auto;scrollbar-width:none;-ms-overflow-style:none;box-sizing:border-box;text-align:center;position:relative;box-shadow:0 24px 70px rgba(34,28,41,.45)}
#sentPop .box::-webkit-scrollbar{display:none;width:0;height:0}
#sentPop .badge2{display:inline-block;background:var(--lavsoft);color:var(--accent);border-radius:999px;padding:5px 18px;font-size:15px;font-weight:800;letter-spacing:.06em}
#sentPop .g{display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:10px;margin:24px 0 6px;line-height:1.5;white-space:normal}
#sentPop .g .tok{display:inline-flex;align-items:center;font-size:clamp(30px,5.2vw,44px);font-weight:800;padding:6px 18px;border-radius:14px;white-space:nowrap;word-break:keep-all;max-width:100%%;box-sizing:border-box}
#sentPop .g .pause{flex:0 0 auto}
#sentPop .z{font-size:clamp(20px,3vw,26px);color:var(--dim);margin:16px 0 4px;line-height:1.6;white-space:pre-wrap}
#sentPop .sentvideo{min-height:48px;padding:10px 36px;font-size:19px;font-weight:800;margin:16px 0 4px}
#sentPop .popnav{position:sticky;bottom:-1px;display:flex;align-items:center;justify-content:space-between;gap:10px;margin-top:16px;padding:12px 2px 2px;background:#fff}
#sentPop .popnav button{min-height:48px;padding:8px 20px;border-radius:999px;font-size:17px;font-weight:800;margin:0;flex:1;max-width:220px}
#sentPop .popcount{color:var(--dim);font-size:15px;font-weight:800;white-space:nowrap}
#sentPop .x{position:absolute;top:12px;right:12px;width:44px;height:44px;padding:0;margin:0;border-radius:50%%;font-size:22px;line-height:1}
body.proj-big #sentPop .g .tok{font-size:clamp(38px,6vw,56px)}
body.proj-big #sentPop .z{font-size:30px}
@media(max-width:640px){#sentPop{padding:10px}#sentPop .box{padding:20px 16px 14px;border-radius:20px}#sentPop .g{gap:8px;margin:18px 0 4px}#sentPop .g .tok{font-size:30px;padding:5px 13px;white-space:normal;overflow-wrap:break-word}#sentPop .z{font-size:20px}#sentPop .popnav{gap:8px}#sentPop .popnav button{min-height:46px;padding:7px 10px;font-size:16px}#sentPop .x{top:10px;right:10px;width:42px;height:42px;font-size:20px}}

/* 影片彈窗（2026-12-24）：逐句/課文影片彈窗播，關閉回原處或句子彈窗，詞彙彈窗在上層 */
#vidPop{position:fixed;inset:0;background:rgba(34,28,41,.45);backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);display:none;place-items:center;z-index:95;padding:14px}
#vidPop .box{background:#fff;border-radius:24px;padding:18px 20px 14px;max-width:880px;width:100%%;max-height:94dvh;overflow-y:auto;scrollbar-width:none;-ms-overflow-style:none;box-sizing:border-box;text-align:center;position:relative;box-shadow:0 24px 70px rgba(34,28,41,.45)}
#vidPop .box::-webkit-scrollbar{display:none;width:0;height:0}
#vidPop .badge2{display:inline-block;background:var(--lavsoft);color:var(--accent);border-radius:999px;padding:5px 18px;font-size:15px;font-weight:800;letter-spacing:.06em}
#vidPop .vwrap{width:max(240px,min(100%%,780px,calc((100dvh - 360px)*1.3333)));margin:12px auto 0}
#vidPop #vidPopStatus{margin:8px 0 0;color:var(--dim);font-weight:700}
#vidPop .g{display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:8px;margin:12px 0 2px;line-height:1.5;white-space:normal}
#vidPop .g .tok{display:inline-flex;align-items:center;font-size:clamp(24px,4vw,34px);font-weight:800;padding:5px 15px;border-radius:13px;white-space:nowrap;word-break:keep-all;max-width:100%%;box-sizing:border-box}
#vidPop .g .pause{flex:0 0 auto}
#vidPop .z{font-size:clamp(18px,2.6vw,22px);color:var(--dim);margin:8px 0 2px;line-height:1.55;white-space:pre-wrap}
#vidPop .vidtools{margin-top:10px}
#vidPop .vidtools button{min-height:46px;padding:8px 30px;font-size:17px;font-weight:800;margin:0}
#vidPop .popnav{position:sticky;bottom:-1px;display:flex;align-items:center;justify-content:space-between;gap:10px;margin-top:10px;padding:10px 2px 2px;background:#fff}
#vidPop .popnav button{min-height:48px;padding:8px 20px;border-radius:999px;font-size:17px;font-weight:800;margin:0;flex:1;max-width:220px}
#vidPop .popcount{color:var(--dim);font-size:15px;font-weight:800;white-space:nowrap}
#vidPop .x{position:absolute;top:12px;right:12px;width:44px;height:44px;padding:0;margin:0;border-radius:50%%;font-size:22px;line-height:1;z-index:2}
body.proj-big #vidPop .g .tok{font-size:clamp(30px,4.6vw,42px)}
body.proj-big #vidPop .z{font-size:26px}
body.proj-big #vidPop .vwrap{width:max(240px,min(100%%,780px,calc((100dvh - 400px)*1.3333)))}
@media(max-width:640px){#vidPop{padding:10px}#vidPop .box{padding:16px 14px 12px;border-radius:20px}#vidPop .vwrap{width:max(220px,min(100%%,calc((100dvh - 380px)*1.3333)))}#vidPop .g{gap:7px;margin:10px 0 2px}#vidPop .g .tok{font-size:23px;padding:4px 11px;white-space:normal;overflow-wrap:break-word}#vidPop .z{font-size:18px}#vidPop .popnav{gap:8px}#vidPop .popnav button{min-height:46px;padding:7px 10px;font-size:16px}#vidPop .x{top:10px;right:10px;width:42px;height:42px;font-size:20px}}


.grid{grid-template-columns:repeat(auto-fill,minmax(150px,1fr))}
.card{background:#fff;border:1px solid var(--line);border-radius:16px;padding:14px 10px 10px;transition:border-color .18s,transform .18s}
.card:hover{border-color:color-mix(in srgb,var(--lav) 48%%,#fff)}
.card img{background:#fff;border:1px solid var(--line);border-radius:12px}
.card .w{font-size:22px;font-weight:900;letter-spacing:.06em;color:var(--ink)}
.card .noimg{background:color-mix(in srgb,var(--accentsoft) 55%%,#fff);border:1px solid var(--line);color:var(--dim)}
.qa,.patex{background:#fff;border:1px solid var(--line);border-radius:18px;padding:18px;box-shadow:0 2px 10px rgba(76,82,97,.07)}
.qa .q .g,.patex .g{color:var(--ink)}
.qa .q .z,.patex .z{color:var(--dim)}
.slotdesc{color:var(--ink)}
.slotimg{border:0;border-radius:14px;background:transparent}
.empty{border:2px dashed var(--lav);background:var(--accentsoft);color:var(--dim)}
.imgbtn{background:var(--accent);border-color:var(--accent);color:#fff;box-shadow:var(--shadow)}
.ansbox{border:2px dashed var(--lav);border-radius:16px;background:var(--accentsoft);min-height:76px;padding:12px}
button.tok{border:1px solid color-mix(in srgb,var(--lav) 42%%,#fff);background:#fff;color:color-mix(in srgb,var(--ink) 92%%,#fff);border-radius:13px;padding:10px 18px;box-shadow:0 2px 8px rgba(76,82,97,.08)}
button.tok:hover{background:color-mix(in srgb,var(--lavsoft) 55%%,#fff);border-color:color-mix(in srgb,var(--lav) 55%%,#fff)}
#ansBox button.tok{background:color-mix(in srgb,var(--lavsoft) 55%%,#fff);border-color:color-mix(in srgb,var(--accent) 45%%,#fff)}button.tok{touch-action:none;cursor:grab}button.tok:active{cursor:grabbing}button.tok.dragging{opacity:.35}.ansbox.dragover{border-color:var(--accent);background:var(--lavsoft);box-shadow:inset 0 0 0 2px var(--lav)}.ansbox.dropend{box-shadow:inset -4px 0 0 var(--accent)}#ansBox button.tok.dropbefore{box-shadow:-5px 0 0 var(--accent)}#tokBox.dragover{outline:2px dashed var(--lav);outline-offset:4px;border-radius:14px}.dragghost{position:fixed;z-index:999;pointer-events:none;opacity:.92;transform:scale(1.06);margin:0}
button.tok.right{background:color-mix(in srgb,var(--mintsoft) 70%%,#fff);border-color:color-mix(in srgb,var(--mint) 45%%,#fff)}
.cat{background:#fff;border:1px solid var(--line);border-radius:16px;padding:14px 16px;margin:0 0 14px}#catEdit input{font:inherit;padding:5px 8px;border-radius:999px;border:1.5px solid var(--line);margin:2px;background:#fff}#catEdit button{padding:5px 10px}
.cat b{color:var(--ink);font-family:var(--serif)}
.line{border:1px solid var(--line);border-radius:16px;padding:12px 14px;margin:0 0 10px}
.line .g{color:var(--ink)}
details{background:#fff;border:1px solid var(--line);border-radius:16px;padding:0;overflow:hidden}
details summary{padding:15px 18px;font-family:var(--serif);font-weight:900;font-size:17px;color:var(--ink)}
details>*:not(summary){margin-left:18px;margin-right:18px}
details>*:last-child{margin-bottom:16px}
.small{color:var(--dim)}
.score{color:var(--accent)}
.ordmeta .score,#qTitle{background:var(--lavsoft);border-color:var(--lav);color:var(--accent)}
#pop .box{border-radius:22px}

/* ===== 綜合活動練習版面整理（2026-12-22）：圖上題下直式，上課投影更清楚 ===== */
.slotwrap{grid-template-columns:1fr;gap:14px;align-items:start}
.slotimgcol{display:flex;flex-direction:column;gap:10px;position:static}
.slotimg{width:100%%;height:auto;max-height:none;object-fit:contain;background:transparent}
.slotimgcol .imgtools{margin:0;display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.slotqcol{display:flex;flex-direction:column;gap:12px}
.qhead{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:nowrap}
.qcount{margin:0;white-space:nowrap;font-size:18px}
.qtools{margin:0;display:flex;gap:8px;flex-wrap:nowrap}
.qtools button,.qnav button,.qa button,.imgbtn{height:42px;padding:0 20px;font-size:16px;font-weight:700;display:inline-flex;align-items:center;justify-content:center;white-space:nowrap;margin:0;box-sizing:border-box}
.qa{padding:20px}
.qa button{margin-top:16px}
.qnav{display:flex;flex-wrap:nowrap;gap:8px;align-items:center;margin:0 0 0 auto;width:auto}
.qnav>button{flex:0 1 auto;min-width:0}
.qnav .qnum{flex:0 0 42px;width:42px;padding:0;border-radius:50%%}
#slotBtns{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:4px}
#slotBtns button{height:42px;padding:0 20px;font-size:16px;font-weight:700}
@media (max-width:760px){
 .slotwrap{grid-template-columns:1fr;gap:12px}
 .slotimg{max-height:none}
 .qhead{flex-wrap:wrap}
 .qtools button,.qnav button,.qa button,.imgbtn{height:40px;padding:0 14px;font-size:15px}
 .qnav{margin-left:0}
 .qnav .qnum{flex-basis:40px;width:40px}
}
#pop .word{font-family:var(--serif);color:var(--ink)}
footer{margin-top:48px;color:var(--dim);font-size:13px}
footer a{color:var(--accent)}
/* 綜合任務（Muse di-9ce-zong-he-ren-wu-qia theme.css 移植，class 加前綴避免與單元頁衝突） */
.mwrap{max-width:1080px;margin:0 auto;padding:0 16px 64px}
.mwrap .portal-back{display:inline-flex;align-items:center;gap:6px;color:#7c5cbf;font-weight:700;text-decoration:none;padding:10px 4px;font-size:15px;background:none;box-shadow:none;min-height:0}
.mwrap .portal-back:hover{text-decoration:underline;filter:none}
.mhero{text-align:center;padding:6px 0 4px}
.mhero .kicker{display:inline-block;font-size:13px;font-weight:700;letter-spacing:.18em;color:#7c5cbf;background:#eff4fa;border:1px solid #dde6f1;border-radius:999px;padding:4px 14px}
.mhero h1{font-family:var(--serif);font-weight:900;margin:14px 0 6px;font-size:clamp(30px,6vw,46px);line-height:1.25;background:linear-gradient(92deg,#333876,var(--accent,#7c5cbf));-webkit-background-clip:text;background-clip:text;color:transparent}
.mhero .sub{color:#9297a3;font-size:clamp(15px,2.6vw,18px);margin:0 auto;max-width:640px;line-height:1.7}
.mhero .hero-img{width:100%%;border-radius:24px;margin-top:18px;display:block;box-shadow:0 8px 28px rgba(157,139,177,.16);border:3px solid #fff}
.journey{margin-top:22px;background:#fff;border:1px solid #dde6f1;border-radius:24px;box-shadow:0 8px 28px rgba(157,139,177,.16);padding:18px 14px 14px}
.journey h2{font-family:var(--serif);font-size:20px;margin:0 0 4px;text-align:center;color:#4c5261}
.journey .hint{text-align:center;color:#9297a3;font-size:14px;margin:0 0 14px}
.journey-track{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;position:relative}
.journey-track::before{content:"";position:absolute;left:10%%;right:10%%;top:27px;height:6px;border-radius:999px;opacity:.55;background:linear-gradient(90deg,color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 35%%,#fff),color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 60%%,#fff))}
.station-btn{position:relative;background:none;border:none;cursor:pointer;display:flex;flex-direction:column;align-items:center;gap:6px;padding:0 2px;font-family:var(--sans);color:#4c5261;margin:0;min-height:0}
.station-btn:hover{background:none}
.station-dot{width:54px;height:54px;border-radius:50%%;display:grid;place-items:center;font-size:24px;background:#fff;border:3px solid var(--sc,#7c5cbf);box-shadow:0 4px 14px rgba(76,82,97,.14);transition:transform .18s ease;position:relative;z-index:1}
.station-btn:hover .station-dot{transform:translateY(-3px) scale(1.05)}
.station-btn.active .station-dot{background:var(--sc);transform:scale(1.12)}
.station-name{font-weight:700;font-size:clamp(12px,2.4vw,15px);line-height:1.35;text-align:center;min-height:2.7em;display:flex;align-items:flex-start;justify-content:center;width:100%%;}
.station-unit{font-size:12px;color:#9297a3;line-height:1.4;white-space:nowrap} 
.station-stamp{position:absolute;top:-8px;right:calc(50%% - 40px);z-index:2;background:var(--sc);color:#fff;font-size:11px;font-weight:900;border-radius:999px;padding:2px 8px;transform:rotate(10deg);box-shadow:0 3px 8px rgba(76,82,97,.25)}
.station-progress{font-size:12px;color:#9297a3;font-weight:700;line-height:1.4;white-space:nowrap} 
.all-stamps{margin-top:14px;text-align:center;font-weight:900;font-size:17px;color:#7c5cbf;background:linear-gradient(120deg,#ffffff,color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 12%%,#fff));border-radius:14px;padding:12px}
nav.mnav{position:sticky;top:0;z-index:30;margin:22px 0 0;background:rgba(250,252,254,.92);backdrop-filter:blur(8px);border:1px solid #dde6f1;border-radius:999px;display:flex;gap:4px;padding:5px;overflow-x:auto;flex-wrap:nowrap}
nav.mnav a{flex:1;display:flex;align-items:center;text-align:center;justify-content:center;white-space:nowrap;text-decoration:none;color:#4c5261;font-weight:700;font-size:clamp(12px,3.4vw,14px);padding:9px 4px;border-radius:999px;border:none;background:transparent;min-height:0}
nav.mnav a:hover{background:#eff4fa;color:#7c5cbf}
nav.mnav a.home{background:#7c5cbf;color:#fff}
nav.mnav a.home:hover{background:#7c5cbf;color:#fff;filter:brightness(1.06)}
.mwrap section.block{margin-top:40px;scroll-margin-top:76px;background:none;padding:0;box-shadow:none;border-radius:0}
.mwrap .sec-head h2{font-size:clamp(23px,4.5vw,30px);color:#4c5261}
.mwrap .sec-head .en{font-size:13px;letter-spacing:.14em}
.mwrap .sec-desc{color:#9297a3;line-height:1.75;margin:8px 0 0;font-size:15px}
.culture-explain{margin-top:16px;background:linear-gradient(120deg,#ffffff,color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 12%%,#fff));border:1px solid #dde6f1;border-radius:22px;padding:18px 20px;box-shadow:0 8px 28px rgba(157,139,177,.16)}
.culture-explain-toggle{display:flex;align-items:center;justify-content:space-between;gap:12px;width:100%%;background:none;border:none;cursor:pointer;padding:2px 0;margin:0;font-family:var(--serif);font-size:19px;font-weight:700;color:#7c5cbf;text-align:left;line-height:1.5;min-height:0}
.culture-explain-toggle:hover{background:none}
.culture-explain-chevron{flex:0 0 auto;font-family:var(--sans);font-size:13px;font-weight:900;color:#fff;background:#7c5cbf;border-radius:999px;padding:5px 14px;white-space:nowrap}
.culture-explain-toggle[aria-expanded="true"]{margin-bottom:10px}
.culture-explain p{margin:0 0 10px;line-height:1.85;font-size:15px;color:#4c5261}
.culture-explain ul{margin:0 0 10px;padding-left:22px;line-height:1.9;font-size:15px;color:#4c5261}
.culture-explain .culture-explain-note{margin-bottom:0;color:#9297a3;font-weight:700}
.station-tabs{display:flex;gap:6px;flex-wrap:nowrap;justify-content:flex-start;justify-content:safe center;overflow-x:auto;overflow-y:hidden;margin-top:14px;padding:2px 2px 6px;scrollbar-width:none;-webkit-overflow-scrolling:touch;scroll-snap-type:x proximity}
.station-tabs::-webkit-scrollbar{display:none}
.station-tab{flex:0 0 auto;scroll-snap-align:center;display:inline-flex;align-items:center;justify-content:center;gap:4px;height:38px;min-height:38px;padding:0 14px;border:1.5px solid var(--sc);background:#fff;color:#4c5261;border-radius:999px;font-weight:700;font-size:13.5px;line-height:1;white-space:nowrap;cursor:pointer;font-family:var(--sans);margin:0;box-shadow:0 2px 8px rgba(76,82,97,.08)}
.station-tab:hover{background:#fff}
.station-tab.active{background:var(--sc);color:#fff;font-weight:900;box-shadow:0 4px 14px rgba(76,82,97,.22)}
@media(max-width:640px){.station-tabs{gap:5px;margin-top:12px}.station-tab{height:36px;min-height:36px;padding:0 12px;font-size:13px}}
.deck-zone{margin-top:16px;border-radius:24px;padding:20px 16px 18px;background:var(--sc-soft);border:1px solid #dde6f1;scroll-margin-top:76px}
.deck-meta{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap}
.deck-meta .where{font-weight:900;font-size:17px;color:#4c5261}
.deck-meta .count{color:#9297a3;font-size:14px;font-weight:700}
.task-card{margin:16px auto 0;max-width:640px;background:#fff;border-radius:22px;border:3px solid var(--sc);box-shadow:0 14px 34px rgba(76,82,97,.16);padding:22px 22px 18px;position:relative;overflow:hidden}
.task-card::before{content:"";position:absolute;inset:0 0 auto 0;height:10px;background:linear-gradient(90deg,color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 35%%,#fff),color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 60%%,#fff))}
.task-card.flip{animation:cardIn .45s ease}
@keyframes cardIn{from{transform:rotateY(72deg) scale(.96);opacity:.2}to{transform:rotateY(0) scale(1);opacity:1}}
.card-type{display:inline-block;font-size:13px;font-weight:900;letter-spacing:.1em;color:#fff;background:var(--sc);border-radius:999px;padding:3px 12px}
.card-type.culture{background:#7c5cbf}
.task-card h3{font-family:var(--serif);font-size:clamp(21px,4.5vw,27px);margin:12px 0 8px;line-height:1.4;color:#4c5261}
.task-card .body{font-size:clamp(16px,3.4vw,19px);line-height:1.85;margin:0;color:#4c5261}
.task-card .gloss{margin-top:14px;background:var(--sc-soft);border-radius:14px;padding:14px 16px}
.task-card .gloss .g{font-size:clamp(19px,4.4vw,25px);font-weight:900;line-height:1.7;margin:0;color:#4c5261}
.task-card .gloss .t{color:#9297a3;font-size:16px;margin:6px 0 0;line-height:1.7}
.task-card .hint-line{margin-top:12px;color:#9297a3;font-size:14px;line-height:1.7}
.done-badge{position:absolute;top:20px;right:16px;transform:rotate(12deg);border:3px solid var(--sc);color:var(--sc);font-weight:900;border-radius:10px;padding:2px 10px;font-size:15px;background:rgba(255,255,255,.85)}
.discuss-box{margin:14px 0 4px;background:linear-gradient(120deg,#ffffff,color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 12%%,#fff));border:1.5px dashed #7c5cbf;border-radius:16px;padding:14px 16px}
.discuss-tag{display:inline-block;font-size:12px;font-weight:900;letter-spacing:.06em;color:#fff;background:#7c5cbf;border-radius:999px;padding:3px 12px}
.discuss-q{font-size:clamp(18px,4vw,22px);font-weight:900;line-height:1.6;margin:10px 0 6px;color:#4c5261}
.discuss-src{color:#9297a3;font-size:14px;line-height:1.75;margin:0}
.deck-actions{display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin-top:18px}
.mbtn{border:none;cursor:pointer;font-family:var(--sans);font-weight:900;border-radius:999px;padding:12px 24px;font-size:16px;background:#7c5cbf;color:#fff;box-shadow:0 6px 18px rgba(157,139,177,.35);transition:transform .15s ease,opacity .15s ease;margin:0}
.mbtn:hover{transform:translateY(-2px);background:#7c5cbf}
.mbtn.station{background:var(--sc);box-shadow:0 6px 18px rgba(76,82,97,.25)}
.mbtn.station:hover{background:var(--sc)}
.mbtn.ghost{background:#fff;color:#7c5cbf;border:2px solid #dde6f1;box-shadow:none}
.mbtn.ghost:hover{background:#eff4fa}
.mbtn.small{padding:8px 16px;font-size:14px}
.mbtn.danger{background:#fff;color:#94b3d7;border:2px solid #d0dff0;box-shadow:none}
.mbtn.danger:hover{background:#fff}
.card-chips{display:flex;gap:8px;flex-wrap:wrap;justify-content:center;margin-top:16px}
.card-chip{border:2px solid #dde6f1;background:#fff;border-radius:999px;padding:6px 14px;font-size:13px;font-weight:700;cursor:pointer;font-family:var(--sans);color:#4c5261;margin:0}
.card-chip:hover{background:#fff}
.card-chip.current{border-color:var(--sc);background:var(--sc-soft)}
.card-chip.done{color:#9297a3}
.card-chip.done::after{content:" ✓";color:var(--sc);font-weight:900}
.toggle-row{display:flex;gap:16px;flex-wrap:wrap;align-items:center;margin-top:14px;justify-content:center}
.toggle-row label{display:inline-flex;gap:7px;align-items:center;font-weight:700;font-size:14px;cursor:pointer;padding:6px 2px;color:#4c5261}
.toggle-row input{width:19px;height:19px;accent-color:#7c5cbf}
.meditor{margin-top:16px;background:#fff;border:2px dashed #dde6f1;border-radius:20px;padding:16px}
.meditor h3{margin:0 0 4px;font-family:var(--serif);font-size:18px;color:#4c5261}
.meditor .note{color:#9297a3;font-size:13px;margin:0 0 12px;line-height:1.7}
.edit-card{border:1px solid #dde6f1;border-radius:14px;padding:12px;margin-bottom:10px}
.edit-card .row{display:flex;gap:8px;flex-wrap:wrap}
.mfield{display:flex;flex-direction:column;gap:4px;flex:1 1 180px}
.mfield label{font-size:12px;font-weight:700;color:#9297a3}
.mfield input,.mfield textarea,.mfield select{font-family:var(--sans);font-size:15px;color:#4c5261;border:1.5px solid #dde6f1;border-radius:10px;padding:8px 10px;background:#fdfeff;width:100%%;box-sizing:border-box}
.mfield textarea{min-height:64px;resize:vertical;line-height:1.6}
.cat-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px;margin-top:16px}
.cat-box{background:#fff;border:1px solid #dde6f1;border-radius:18px;padding:14px;box-shadow:0 8px 28px rgba(157,139,177,.16)}
.cat-box h3{margin:0 0 10px;font-size:15px;display:flex;justify-content:space-between;align-items:center;color:#4c5261;font-family:var(--sans)}
.cat-box h3 .from{font-size:11px;color:#fff;border-radius:999px;padding:2px 9px;font-weight:900}
.opt-row{display:flex;flex-wrap:wrap;gap:6px}
.opt{border:2px solid #dde6f1;background:#fff;border-radius:999px;padding:6px 13px;font-size:14px;font-weight:700;cursor:pointer;font-family:var(--sans);color:#4c5261;margin:0}
.opt:hover{background:#fff}
.opt.sel{background:#7c5cbf;border-color:#7c5cbf;color:#fff}
.script-box{margin-top:18px;background:#fff;border:1px solid #dde6f1;border-radius:22px;box-shadow:0 8px 28px rgba(157,139,177,.16);padding:20px 18px}
.script-box h3{font-family:var(--serif);margin:0 0 4px;font-size:20px;color:#4c5261}
.script-line{display:flex;gap:12px;padding:12px 14px;margin:8px 0;border-radius:16px;align-items:flex-start}
.script-line:last-of-type{border-bottom:none}
.role-tag{flex:0 0 auto;font-weight:900;font-size:13px;color:#fff;border-radius:999px;padding:4px 12px;margin-top:3px;min-width:52px;text-align:center;box-sizing:border-box}
.script-line .lines{flex:1;min-width:0}
.script-line .g{font-size:clamp(17px,3.8vw,21px);font-weight:900;line-height:1.65;margin:0;color:#4c5261}
.script-line .t{color:#9297a3;margin:3px 0 0;line-height:1.65;font-size:15px}
.script-line input{width:100%%;box-sizing:border-box;font-family:var(--sans);border:1.5px solid #dde6f1;border-radius:10px;padding:8px 10px;margin-bottom:6px;font-size:16px;color:#4c5261}
.script-line select{font-family:var(--sans);font-weight:700;border-radius:999px;border:2px solid #dde6f1;padding:6px 10px;color:#4c5261;background:#fff}
.line-tools{display:flex;flex-direction:column;gap:4px}
.icon-btn{border:1.5px solid #dde6f1;background:#fff;border-radius:10px;width:36px;height:36px;cursor:pointer;font-size:15px;color:#9297a3;display:grid;place-items:center;font-family:var(--sans);margin:0;padding:0;min-height:0}
.culture-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:14px;margin-top:16px}
.culture-card{background:#fff;border:1px solid #dde6f1;border-top:8px solid var(--sc);border-radius:20px;box-shadow:0 8px 28px rgba(157,139,177,.16);padding:18px}
.culture-card .from{font-size:12px;font-weight:900;color:var(--sc);letter-spacing:.08em}
.culture-card h3{font-family:var(--serif);font-size:20px;margin:6px 0 8px;color:#4c5261}
.culture-card p{line-height:1.85;margin:0;font-size:15px;color:#4c5261}
.culture-card .qs{margin-top:12px;background:var(--sc-soft);border-radius:14px;padding:12px 14px}
.culture-card .qs b{font-size:13px;color:var(--sc)}
.culture-card .qs ol{margin:6px 0 0;padding-left:20px;line-height:1.8;font-size:14px;color:#4c5261}
.culture-card .qs li{margin-bottom:10px}
.culture-card .qs li:last-child{margin-bottom:0}
.qs-card-btn{display:block;margin-top:6px;width:100%%;text-align:left;border:2px solid var(--sc);background:#fff;color:#4c5261;border-radius:12px;padding:8px 12px;font-family:var(--sans);font-size:14px;font-weight:700;cursor:pointer;line-height:1.5;margin-left:0;margin-right:0}
.qs-card-btn:hover{background:var(--sc-soft)}
.howto{margin-top:16px;background:linear-gradient(120deg,#ffffff,color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 12%%,#fff));border:1px solid #dde6f1;border-radius:22px;padding:18px 20px}
.howto h3{font-family:var(--serif);margin:0 0 8px;font-size:18px;color:#4c5261}
.howto ol{margin:0;padding-left:22px;line-height:1.95;font-size:15px;color:#4c5261}
.mnotice{text-align:center;color:#9297a3;font-size:14px;margin-top:12px;min-height:20px}
.mfooter{margin-top:48px;text-align:center;color:#9297a3;font-size:13px;line-height:1.8}
@media (prefers-reduced-motion:reduce){.task-card.flip{animation:none}html{scroll-behavior:auto}}

@media (max-width:640px){main{padding:0 12px 56px}section{margin:32px 0 0}.hero-card{margin:12px 12px 0;padding:16px}.grid{grid-template-columns:repeat(auto-fill,minmax(132px,1fr))}nav{padding:8px 12px}}

.hero-card h1 .h1-unit{margin-right:.45em}
/* ===== 手機版排版整理（2026-12-22）：對齊邊距/標題不斷孤字/膠囊等寬/主圖變矮 ===== */
@media (max-width:640px){
.portal-bar,.hero-wrap,main{padding-left:14px;padding-right:14px}
.portal-bar{margin-top:12px}
.portal-back{min-height:40px;padding:7px 18px;font-size:14.5px}
.hero-wrap{margin-top:12px}
.hero{border-radius:18px}
.hero img{aspect-ratio:16/8.2;object-fit:cover}
.hero-card{margin:12px 0 0;padding:16px 16px 14px;border-radius:16px}
.hero-tag{font-size:11.5px;letter-spacing:.08em;padding:3px 10px;white-space:nowrap}
.hero-card h1{font-size:27px;line-height:1.3;margin:8px 0 6px}
.hero-card h1 .h1-unit{display:block;font-size:15px;font-weight:700;letter-spacing:.22em;color:var(--accent);margin:0 0 3px}
.hero-card .sub{font-size:14.5px;line-height:1.7}
.hero-meta{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:14px}
.hero-meta span{display:flex;align-items:center;justify-content:center;text-align:center;min-height:34px;padding:5px 6px;font-size:13px;line-height:1.35}
.hero-meta span:last-child{grid-column:1/-1}
nav{margin-top:14px;padding:8px 14px;gap:6px}
nav a{flex:1 1 calc(25%% - 6px);justify-content:center;text-align:center;padding:6px 2px;font-size:13.5px;white-space:nowrap;min-height:38px}
main{padding-bottom:52px}
section{margin:30px 0 0}
}

/* 編輯/上傳/還原按鈕低調化（2026-12-23）：小字、淺邊框、弱色，靠標題列右側；
   學習按鈕（播放/隨機換一組/檢查/抽卡/題目導覽）維持醒目不變。 */
.deck-actions{align-items:center}
.task-btns button:not(.primary),.qtools button,.imgbtn,#pop .exhead button,.ordedit button,#catEdit button,.vocrow button,.ordtok button,.mbtn.ghost,.mbtn.danger,.btn.ghost,.btn.danger,.meditor button,.editor button,#deckTools button{font-size:12.5px;font-weight:500;color:var(--dim);background:rgba(255,255,255,.55);border:1px solid var(--line);border-radius:999px;padding:4px 12px;min-height:32px;height:auto;box-shadow:none;display:inline-flex;align-items:center;justify-content:center;white-space:nowrap;transform:none}
.task-btns button:not(.primary):hover,.qtools button:hover,.imgbtn:hover,#pop .exhead button:hover,.ordedit button:hover,#catEdit button:hover,.vocrow button:hover,.ordtok button:hover,.mbtn.ghost:hover,.mbtn.danger:hover,.btn.ghost:hover,.btn.danger:hover,.meditor button:hover,.editor button:hover,#deckTools button:hover{background:#fff;color:var(--ink);filter:none;transform:none}
@media (max-width:640px){.task-btns button:not(.primary),.qtools button,.imgbtn,#pop .exhead button{font-size:12.5px;padding:4px 10px;min-height:32px;height:auto}}
@media (min-width:641px){#pop{padding:12px}#pop .box{max-height:94dvh;padding:10px 12px 8px}#pop .badge2{font-size:13px;padding:3px 12px}#pop .word{font-size:34px;margin:5px 0 8px;line-height:1.15}#pop img{height:min(54dvh,calc(94dvh - 300px));max-height:min(54dvh,calc(94dvh - 300px))}#pop .noimg{padding:40px 0}#pop .imgtools{margin-top:8px}#pop .ex{margin-top:6px;padding:8px 12px}#pop .ex .g{font-size:22px;line-height:1.35}#pop .ex .z{font-size:17px;line-height:1.4}#pop .popnav{margin-top:6px;padding-top:4px}#pop .popnav button{min-height:40px;padding:6px 16px}body.proj-big #pop img{height:min(42dvh,calc(94dvh - 380px));max-height:min(42dvh,calc(94dvh - 380px))}}

"""

# 教室分流：?room=N 時課文/句型/劇本/任務詞彙/詞彙清單/練習題/語序答案/綜合任務卡組
# 雲端與本機鍵加 _roomN 後綴，練習圖片與例句也分流（第一次開啟複製共用版一次）；詞彙圖片是學習網站共用圖庫，不分流；
# 無 room 參數維持原鍵（既有資料不受影響）。room 只接受英數/-（不接受底線，避免 ?room=1__init 與初始化標記鍵混淆）。
# 全新教室第一次開啟（任一頁面）一次複製共用版全部42鍵當起點（先寫 sentinel 封印再複製）；
# 已存在的教室把未造訪的空鍵封印為空、不複製，共用版後來的編輯/照片不會流進教室。
# 入口可自助「＋增加教室」與編輯老師代稱：每一冊教室清單+代稱各自獨立，
# 存本冊雲端鍵 book9RoomNames（不加 _roomN），本機 localStorage 同鍵，不與其他冊/節日教材共用。
ROOM_JS=r"""
/* 教室分流 ?room=N：課文/句型/劇本/詞彙/練習題/語序/任務卡組/練習圖片/例句各教室獨立保存；詞彙圖片為學習網站共用圖庫 */
const ROOM=(()=>{try{const r=new URLSearchParams(location.search).get("room")||"";return /^[A-Za-z0-9-]{1,24}$/.test(r)?r:"";}catch(_){return "";}})();
const ROOM_SUFFIX=ROOM?"_room"+ROOM:"";
const ROOM_FB="https://tsl-learning-5681f-default-rtdb.asia-southeast1.firebasedatabase.app";
const ROOM_KEYS=(()=>{const ks=[];for(let u=1;u<=5;u++)["Lesson","Patterns","Vocab","Examples","Images","Slots","Order","Script"].forEach(s=>ks.push("book9unit"+u+s));ks.push("book9MissionDeck","book9MissionScript");return ks;})();
const RECOPY_KEYS=ROOM_KEYS.slice();
/* 本機既有使用快照（script 解析當下、任何載入器寫入本機之前擷取）：
   本教材已有本教室的本機資料或初始化標記＝這間教室已在使用中，
   之後未造訪過的鍵只能封印為空，絕不能再複製後來改過的共用版。 */
const _roomLocalExisting=(()=>{if(!ROOM)return false;try{return Object.keys(localStorage).some(k=>
 (k.startsWith("roomInit:")&&k.includes("/book9")&&k.includes(ROOM_SUFFIX))||
 (k.startsWith("book9")&&k.endsWith(ROOM_SUFFIX)));}catch(_){return false;}})();
/* 教室版初始化（防共用版滲入教室）：
   - 全新教室（全部鍵無資料、無標記、本機也沒用過）第一次開啟才複製共用版當起點；
     複製前先把 sentinel {__empty:1} 寫進教室鍵封印，再寫複製內容，
     所以複製 PUT 失敗、標記 PUT 失敗都不會讓之後的開啟複製到更新的共用版
     （老師仍可用「重新複製共用版」主動覆蓋）。共用版是空的也寫 sentinel 封印。
   - 已存在的教室（任一鍵有資料/sentinel/標記，或本機用過）：未初始化的空鍵
     一律封印 sentinel＋標記，不複製共用版（未造訪單元不會吃到共用版後來的編輯）。
   - sentinel 讀回時視為空（回傳 null；圖片載入用 keepEmpty 取得 {__empty:1}，
     讓雲端刪除能權威地清空本機圖片）。同一鍵並發讀取共用同一個 promise。 */
const _roomInFlight={};
function _isSentinel(d){return !!d&&typeof d==="object"&&!Array.isArray(d)&&Object.keys(d).length===1&&d.__empty===1;}
function _cloudEmpty(d){return d==null||(typeof d==="object"&&Object.keys(d).length===0);}
function _roomInitMark(url){const base=url.replace(/\.json$/,"");
 return{cloud:base+"__init.json",local:"roomInit:"+base};}
async function _roomPut(url,val){const r=await fetch(url,{method:"PUT",headers:{"Content-Type":"application/json"},
 body:JSON.stringify(val)});if(!r.ok)throw new Error(r.status);return r;}
async function _roomSetInit(url){const m=_roomInitMark(url);
 try{localStorage.setItem(m.local,"1");}catch(_){}
 try{await _roomPut(m.cloud,{ts:Date.now()});return true;}catch(_){return false;}}
function _roomMarkLocal(url){try{localStorage.setItem(_roomInitMark(url).local,"1");}catch(_){}}
/* 掃描全部教室鍵（shallow，只看有無資料/標記，不下載圖片內容）判定教室是否已存在。
   existing:true 已存在；false 全新；null 無法判定（部分讀取失敗且沒看到既有跡象）
   ——無法判定時不複製也不封印，下次開啟再試，寧可晚一點也不要滲入。 */
let _roomScanPromise=null;
function _roomScan(){
 if(_roomScanPromise)return _roomScanPromise;
 const p=(async()=>{
  const states={};let anyExisting=_roomLocalExisting,unknown=false;
  await Promise.all(ROOM_KEYS.map(async k=>{
   const url=ROOM_FB+"/"+k+ROOM_SUFFIX+".json",m=_roomInitMark(url);
   try{
    const rs=await Promise.all([fetch(url+"?shallow=true"),fetch(m.cloud+"?shallow=true")]);
    if(!rs[0].ok||!rs[1].ok)throw new Error("scan");
    const d=await rs[0].json(),mk=await rs[1].json();
    states[k]={hasData:!_cloudEmpty(d),hasMark:!!mk};
    if(states[k].hasData||states[k].hasMark)anyExisting=true;
   }catch(_){states[k]=null;unknown=true;}}));
  return{existing:anyExisting?true:(unknown?null:false),states:states};})();
 _roomScanPromise=p;
 p.then(r=>{if(r.existing===null&&_roomScanPromise===p)_roomScanPromise=null;},()=>{});
 return p;}
/* 把空鍵封印為 sentinel＋標記（寫前重讀一次，避免蓋掉同時寫入的資料）。 */
async function _sealRoomKey(url){
 try{const r=await fetch(url);if(!r.ok)throw new Error(r.status);const d=await r.json();
  if(!_cloudEmpty(d)){_roomMarkLocal(url);return d;}}catch(_){return undefined;}
 try{await _roomPut(url,{__empty:1});}catch(_){}
 await _roomSetInit(url);
 return{__empty:1};}
async function roomCloudData(url,keepEmpty){
 const out=d=>_isSentinel(d)?(keepEmpty?{__empty:1}:null):d;
 if(!ROOM||url.indexOf(ROOM_SUFFIX)<0){const r=await fetch(url);if(!r.ok)throw new Error(r.status);return out(await r.json());}
 const flightKey=url+(keepEmpty?"|keepEmpty":"");
 if(_roomInFlight[flightKey])return _roomInFlight[flightKey];
 const p=(async()=>{
  const r=await fetch(url);if(!r.ok)throw new Error(r.status);const d=await r.json();
  if(!_cloudEmpty(d)){_roomMarkLocal(url);return out(d);} /* 有資料或 sentinel：已初始化，永不複製 */
  const m=_roomInitMark(url);
  let localInit=false;try{localInit=!!localStorage.getItem(m.local);}catch(_){}
  if(localInit){await _sealRoomKey(url);return out({__empty:1});}
  let cloudInit=false;
  try{const mr=await fetch(m.cloud);if(!mr.ok)return null;cloudInit=!!(await mr.json());}
  catch(_){return null;}
  if(cloudInit){await _sealRoomKey(url);return out({__empty:1});}
  const scan=await _roomScan();
  if(scan.existing===null)return null;
  if(scan.existing){await _sealRoomKey(url);return out({__empty:1});}
  /* 全新教室：先封印 sentinel，再複製共用版（共用版空的就只留 sentinel）。 */
  const sr=await fetch(url.replace(ROOM_SUFFIX,""));if(!sr.ok)return null;
  const sd=await sr.json();
  try{await _roomPut(url,{__empty:1});}catch(_){return null;}
  if(_cloudEmpty(sd)||_isSentinel(sd)){await _roomSetInit(url);return out({__empty:1});}
  try{await _roomPut(url,sd);}catch(_){await _roomSetInit(url);return sd;}
  await _roomSetInit(url);
  return sd;})();
 _roomInFlight[flightKey]=p;
 try{return await p;}finally{if(_roomInFlight[flightKey]===p)delete _roomInFlight[flightKey];}}
/* 任一教室頁面（入口/單元/綜合任務）開啟就把全部鍵一次處理完：
   全新教室全部複製共用版；已存在教室把剩下的空鍵封印（不複製），
   之後共用版怎麼改都不會流進未造訪的單元。單鍵失敗不擋其他鍵，下次開啟再補；
   本機標記齊全時直接跳過掃描。不擋畫面載入，與頁面自己的載入器共用 in-flight。 */
async function _initAllRoomKeys(){
 if(!ROOM)return;
 try{
  const allLocal=ROOM_KEYS.every(k=>{try{return !!localStorage.getItem(
   _roomInitMark(ROOM_FB+"/"+k+ROOM_SUFFIX+".json").local);}catch(_){return false;}});
  if(allLocal)return;
  const scan=await _roomScan();
  if(scan.existing===null)return;
  const jobs=ROOM_KEYS.filter(k=>{const s=scan.states[k];return s&&!(s.hasData&&s.hasMark);});
  for(let i=0;i<jobs.length;i+=6){
   await Promise.all(jobs.slice(i,i+6).map(async k=>{
    const url=ROOM_FB+"/"+k+ROOM_SUFFIX+".json",s=scan.states[k];
    try{
     if(s.hasData){_roomMarkLocal(url);return;}
     if(scan.existing){await _sealRoomKey(url);return;}
     await roomCloudData(url);
    }catch(_){}}));}
 }catch(_){}}
_initAllRoomKeys();
const ROOM_QS=ROOM?"?room="+encodeURIComponent(ROOM):"";
function preserveRoomLinks(){if(!ROOM)return;document.querySelectorAll("a[href]:not([data-room-pick])").forEach(a=>{const h=a.getAttribute("href");if(/^(index|unit[1-5]|mission)\.html$/.test(h))a.setAttribute("href",h+ROOM_QS);});}
function showRoomBadge(){if(!ROOM||document.querySelector("[data-room-pick]"))return;const b=document.createElement("span");b.className="room-badge";b.id="roomBadge";const t=roomLabel(ROOM)+"（本教室獨立保存）";b.textContent=t;b.title=t;const host=document.querySelector(".hero-tag,.kicker");if(host&&host.parentNode)host.parentNode.insertBefore(b,host.nextSibling);else if(document.body)document.body.insertBefore(b,document.body.firstChild);}
/* 教室清單＋老師代稱：每一冊各自獨立（不分教室，但分冊），存本冊雲端鍵
   book9RoomNames（{names:{房號:代稱},rooms:[房號…],ts}，不加 _roomN 後綴），
   本機 localStorage 同鍵備份。在本冊新增教室或改代稱，只影響本冊，不影響其他冊/節日教材。
   舊資料沒有 rooms 時預設教室1～4，向後相容。老師可自己按「＋增加教室」加新教室，
   不必找人改程式；只加不刪，避免誤刪別人的教室。 */
const LS_ROOM_NAMES="book9RoomNames";
let editingRoomNames=false;
function sanitizeRooms(list,names){const set=new Set(["1","2","3","4"]);
 (Array.isArray(list)?list:[]).concat(Object.keys(names||{})).forEach(r=>{
  r=String(r);if(/^[1-9][0-9]{0,2}$/.test(r))set.add(r);});
 if(/^[1-9][0-9]{0,2}$/.test(ROOM))set.add(ROOM);
 return[...set].sort((a,b)=>Number(a)-Number(b)).slice(0,50);}
let roomNames=(()=>{try{const d=JSON.parse(localStorage.getItem(LS_ROOM_NAMES)||"{}");
 const names=(d&&typeof d.names==="object"&&d.names)||{};
 return{names,rooms:sanitizeRooms(d&&d.rooms,names),ts:(d&&d.ts)||0};}
 catch(_){return{names:{},rooms:sanitizeRooms([],{}),ts:0};}})();
const roomList=()=>roomNames.rooms||sanitizeRooms([],roomNames.names);
function roomLabel(r){if(!r)return"共用版";
 const n=String((roomNames.names||{})[r]||"").trim();return n||("教室 "+r);}
function setRoomSaveNote(s){const e=document.getElementById("roomSaveNote");if(e)e.textContent=s;}
function updateRoomNameDisplay(){
 document.querySelectorAll("[data-room-pick]").forEach(a=>{const r=a.getAttribute("data-room-pick"),t=roomLabel(r);
  a.title=t;const s=a.querySelector(".rp-name");if(s)s.textContent=t;});
 const b=document.getElementById("roomBadge");
 if(b&&ROOM){const t=roomLabel(ROOM)+"（本教室獨立保存）";b.textContent=t;b.title=t;}}
let roomNamesTimer=null;
function persistRoomNames(){roomNames.rooms=roomList();roomNames.ts=Date.now();
 try{localStorage.setItem(LS_ROOM_NAMES,JSON.stringify(roomNames));}catch(_){}
 updateRoomNameDisplay();setRoomSaveNote("教室清單保存中…");
 clearTimeout(roomNamesTimer);
 roomNamesTimer=setTimeout(()=>{fetch(ROOM_FB+"/book9RoomNames.json",{method:"PUT",
  headers:{"Content-Type":"application/json"},body:JSON.stringify(roomNames)})
  .then(()=>setRoomSaveNote("教室清單・✓ 已保存"))
  .catch(()=>setRoomSaveNote("教室清單已保存（本機），雲端稍後再試"));},600);}
function editRoomName(r,val){roomNames.names=roomNames.names||{};val=String(val).slice(0,20);
 if(val.trim())roomNames.names[r]=val;else delete roomNames.names[r];
 persistRoomNames();}
/* 入口教室選擇器：依本冊清單動態產生（共用版＋全部教室），目前教室高亮；
   連結帶 data-room-pick，preserveRoomLinks 不會再把 room 參數加到這些連結上。 */
function renderRoomPick(){const nav=document.getElementById("roomPick");if(!nav)return;
 nav.textContent="";
 const lab=document.createElement("span");lab.className="rp-label";lab.textContent="選擇教室";nav.appendChild(lab);
 ["",...roomList()].forEach(r=>{const a=document.createElement("a");
  a.setAttribute("data-room-pick",r);a.href="index.html"+(r?"?room="+encodeURIComponent(r):"");
  const t=roomLabel(r);a.title=t;
  const s=document.createElement("span");s.className="rp-name";s.textContent=t;a.appendChild(s);
  if(ROOM===r){a.className="on";a.setAttribute("aria-current","true");}
  nav.appendChild(a);});}
function renderRoomNameBox(){const box=document.getElementById("roomNameBox"),
 grid=document.getElementById("roomNameGrid"),btn=document.getElementById("roomNameToggle");
 if(btn)btn.textContent=editingRoomNames?"完成編輯":"✏️ 編輯教室名稱";
 if(!box||!grid)return;box.hidden=!editingRoomNames;if(!editingRoomNames)return;
 grid.textContent="";
 roomList().forEach(r=>{const lab=document.createElement("label");lab.textContent="教室 "+r;
  const inp=document.createElement("input");inp.setAttribute("data-room-name",r);
  inp.value=(roomNames.names||{})[r]||"";inp.placeholder="教室 "+r;inp.maxLength=20;
  inp.addEventListener("input",()=>editRoomName(r,inp.value));
  lab.appendChild(inp);grid.appendChild(lab);});}
function toggleRoomNameEdit(){editingRoomNames=!editingRoomNames;renderRoomNameBox();}
/* 自己增加教室：編號接續現有最大號（5、6…，上限50間），存本冊雲端，只在本冊看得到；
   加完直接打開名稱編輯並聚焦新教室輸入框，讓老師馬上取自己的代稱。
   新教室第一次開啟時，既有的 roomCloudData 邏輯會自動複製共用版當起點。 */
function addRoom(){const rooms=roomList();
 if(rooms.length>=50){setRoomSaveNote("教室已達上限（50 間）");return;}
 const next=String(Math.max(...rooms.map(Number))+1);
 roomNames.rooms=[...rooms,next];editingRoomNames=true;
 persistRoomNames();renderRoomPick();renderRoomNameBox();
 setRoomSaveNote("已增加"+roomLabel(next)+"，可以幫它取老師代稱，再點上方按鈕進入");
 const inp=document.querySelector('[data-room-name="'+next+'"]');
 if(inp){inp.scrollIntoView({block:"center"});inp.focus();}}
async function loadRoomNames(){try{const res=await fetch(ROOM_FB+"/book9RoomNames.json");
 if(!res.ok)return;const d=await res.json();
 if(!d||typeof d!=="object")return;
 const cloudNames=(typeof d.names==="object"&&d.names)||{};
 /* 教室清單取本機與雲端的聯集：別位老師剛加的教室不會被較新的名稱編輯蓋掉。 */
 const merged=sanitizeRooms([...(roomNames.rooms||[]),...(Array.isArray(d.rooms)?d.rooms:[])],
  {...roomNames.names,...cloudNames});
 const namesNewer=(d.ts||0)>(roomNames.ts||0);
 const roomsChanged=merged.join(",")!==roomList().join(",");
 if(!namesNewer&&!roomsChanged)return;
 roomNames={names:namesNewer?cloudNames:roomNames.names,rooms:merged,
  ts:Math.max(d.ts||0,roomNames.ts||0)};
 try{localStorage.setItem(LS_ROOM_NAMES,JSON.stringify(roomNames));}catch(_){}
 renderRoomPick();
 if(editingRoomNames)updateRoomNameDisplay();else{renderRoomNameBox();updateRoomNameDisplay();}
 }catch(_){}}
function markRoomPick(){document.querySelectorAll("[data-room-pick]").forEach(a=>{const on=a.getAttribute("data-room-pick")===ROOM;a.classList.toggle("on",on);if(on)a.setAttribute("aria-current","true");else a.removeAttribute("aria-current");});}
/* 重新複製共用版（入口限定、只在教室版顯示）：老師主動按下才把共用版
   全部編輯/圖片覆蓋回本教室（課文/句型/詞彙/例句/練習圖片/練習題/語序/劇本
   ×5單元＋綜合任務卡組/大挑戰劇本；詞彙圖片是共用圖庫，不需複製）。
   先全部讀取共用版，讀不到就中止、不動本教室；逐鍵寫入後補已初始化標記，
   清掉本教室本機舊編輯再重新整理，避免舊資料在合併時復活。取消確認什麼都不做。 */
let _recopying=false;
async function recopyShared(btn){
 if(!ROOM||_recopying)return;
 if(!confirm("確定要重新複製共用版到「"+roomLabel(ROOM)+"」嗎？\n\n這會覆蓋本教室目前的編輯與圖片，改成和共用版一樣，無法復原。"))return;
 _recopying=true;if(btn){btn.disabled=true;btn.textContent="複製中…";}
 setRoomSaveNote("正在重新複製共用版…");
 try{
  const data=[];
  for(const k of RECOPY_KEYS){const r=await fetch(ROOM_FB+"/"+k+".json");if(!r.ok)throw new Error(k);data.push([k,await r.json()]);}
  for(const [k,d] of data){const url=ROOM_FB+"/"+k+ROOM_SUFFIX+".json";
   const r=await fetch(url,{method:"PUT",headers:{"Content-Type":"application/json"},body:JSON.stringify(d)});
   if(!r.ok)throw new Error(k);await _roomSetInit(url);}
  try{Object.keys(localStorage).filter(x=>x.endsWith(ROOM_SUFFIX)&&!x.startsWith("roomInit:")&&!/-mission(-stamps)?_room/.test(x)).forEach(x=>localStorage.removeItem(x));}catch(_){}
  setRoomSaveNote("已重新複製共用版，重新整理中…");location.reload();
 }catch(e){_recopying=false;if(btn){btn.disabled=false;btn.textContent="重新複製共用版";}
  setRoomSaveNote("複製失敗，請檢查網路後再試一次");}}
function showRecopyBtn(){const b=document.getElementById("recopySharedBtn");if(b)b.hidden=!ROOM;}
document.addEventListener("DOMContentLoaded",()=>{preserveRoomLinks();showRoomBadge();renderRoomPick();renderRoomNameBox();markRoomPick();updateRoomNameDisplay();loadRoomNames();showRecopyBtn();});
"""
# 雲端圖庫選圖（2026-12-27）：詞彙彈窗/練習圖片「從雲端圖庫選」。
# 選圖彈窗一屏（桌機左右、手機上下）、不橫捲；按鈕高/字級比照全冊基準
# （桌機34/14、手機32/13.5，由 BUTTON_MATCH_CSS 統一）。手機詞彙彈窗工具列
# 多一顆鈕後收窄 padding/gap（高與字級不變），四鈕一列不擠出、不橫捲。
LIB_CSS = r"""
#libPop{position:fixed;inset:0;z-index:130;background:rgba(34,28,41,.45);backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);display:none;place-items:center;padding:10px;box-sizing:border-box}
#libPop.open{display:grid}
#libPop .libbox{position:relative;display:flex;flex-direction:column;width:min(860px,calc(100vw - 20px));height:min(720px,calc(100dvh - 20px));max-height:calc(100dvh - 20px);padding:14px;box-sizing:border-box;border-radius:20px;background:linear-gradient(160deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 9%,#fff));border:1px solid var(--ub,#ddd);box-shadow:0 18px 44px rgba(62,67,119,.28);overflow:hidden}
#libPop .libhead{display:flex;align-items:center;gap:8px;margin-right:46px;flex-wrap:wrap}
#libPop .libtitle{font-size:18px;font-weight:900;color:var(--navy,#333876)}
#libPop .libword{display:inline-flex;align-items:center;min-height:26px;padding:2px 12px;border-radius:999px;background:var(--u2,#eee);border:1px solid var(--ub,#ddd);color:var(--navy,#333876);font-size:13px;font-weight:700}
#libPop .libx{position:absolute;top:10px;right:10px;z-index:2}
#libPop .libsearchrow{display:flex;gap:8px;margin-top:10px;align-items:center}
#libPop .libsearch{flex:1 1 auto;min-width:0;height:40px;padding:0 14px;border-radius:999px;border:1px solid var(--ub,#ddd);box-sizing:border-box;color:var(--navy,#333876);background:#fff}
#libPop .libhint{font-size:12.5px;color:var(--slate,#55657c);margin-top:6px;line-height:1.4}
#libPop .libmain{flex:1 1 auto;min-height:0;display:flex;gap:12px;margin-top:8px}
#libPop .libgrid{flex:1 1 auto;min-width:0;overflow-y:auto;overflow-x:hidden;display:grid;grid-template-columns:repeat(auto-fill,minmax(104px,1fr));gap:10px;align-content:start;grid-auto-rows:minmax(152px,auto);padding:2px;box-sizing:border-box}
html body #libPop .libcard{display:flex;flex-direction:column;align-items:stretch;height:auto!important;min-height:0!important;padding:6px!important;border-radius:14px!important;white-space:normal!important;font-size:13px!important;text-align:center;box-sizing:border-box}
html body #libPop .libcard.sel{box-shadow:inset 0 0 0 2px var(--accentline,#7c5cbf),0 4px 14px rgba(62,67,119,.16)!important}
#libPop .libthumb{width:100%;height:96px;flex:0 0 auto;object-fit:contain;background:#fff;border-radius:10px;display:block}
#libPop .libph{width:100%;height:96px;flex:0 0 auto;display:grid;place-items:center;background:linear-gradient(150deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 14%,#fff));border-radius:10px;color:var(--slate,#55657c);font-size:12px;box-sizing:border-box;padding:6px}
#libPop .libname{display:block;margin-top:5px;font-weight:700;color:var(--navy,#333876);overflow-wrap:anywhere;line-height:1.3}
#libPop .libmeta{display:block;font-size:11.5px;color:var(--slate,#55657c);line-height:1.35}
#libPop .libprev{flex:0 0 250px;display:flex;flex-direction:column;min-height:0;min-width:0}
#libPop .libprevimg{width:100%;flex:1 1 auto;min-height:0;object-fit:contain;background:#fff;border:1px solid var(--line,#e3dee9);border-radius:14px;box-sizing:border-box}
#libPop .libprevph{flex:1 1 auto;min-height:0;aspect-ratio:auto}
#libPop .libpname{margin-top:8px;font-size:17px;font-weight:900;color:var(--navy,#333876);overflow-wrap:anywhere;line-height:1.3}
#libPop .libpmeta{font-size:13px;color:var(--slate,#55657c)}
#libPop .libbtns{display:flex;gap:8px;margin-top:10px}
#libPop .libbtns button{flex:1 1 0;min-width:0}
#libPop .libmsg{margin:6px 0 0;min-height:1.2em}
@media(max-width:640px){
#libPop{padding:6px}
#libPop .libbox{width:calc(100vw - 12px);height:calc(100dvh - 12px);max-height:calc(100dvh - 12px);padding:10px}
#libPop .libmain{flex-direction:column}
#libPop .libgrid{grid-template-columns:repeat(auto-fill,minmax(86px,1fr));gap:8px;grid-auto-rows:minmax(146px,auto)}
#libPop .libthumb,#libPop .libph{height:76px}
#libPop .libprev{flex:0 0 auto}
#libPop .libprevimg{height:24dvh;flex:none}
#libPop .libprevph{height:24dvh;flex:none}
html body #pop .box .imgtools,html body.proj-big #pop .box .imgtools{gap:4px!important}
html body #pop .box .imgtools .imgbtn,html body #pop .box .imgtools button,html body.proj-big #pop .box .imgtools .imgbtn,html body.proj-big #pop .box .imgtools button{padding:0 8px!important}
}
@media(max-width:380px){
html body #pop .box .imgtools,html body.proj-big #pop .box .imgtools{gap:3px!important}
html body #pop .box .imgtools .imgbtn,html body #pop .box .imgtools button,html body.proj-big #pop .box .imgtools .imgbtn,html body.proj-big #pop .box .imgtools button{padding:0 6px!important}
}
"""


# 綜合活動句型例句圖片＋選圖「本題圖片」標示（2026-12-27）：只掛單元頁，
# 不進 LIB_CSS，避免 mission 共用 CSS 變動。圖片 contain 不裁主體、無圖不佔版面。
PAT_IMG_CSS = r"""
.patex-img{display:block;width:auto;max-width:100%;max-height:36dvh;object-fit:contain;object-position:center;margin:0 auto 10px;border-radius:14px;background:#fff;box-sizing:border-box}
.patex-img[hidden]{display:none!important}
.patimg-edit{max-height:20dvh;margin:8px auto 6px}
.patimgtools{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin:6px 0 4px}
.patimgtools .imgbtn{display:inline-flex;align-items:center;justify-content:center;cursor:pointer}
.patimgtools button:disabled{opacity:.45;cursor:default}
#libPop .libbadge{display:inline-block;margin-top:4px;padding:1px 9px;border-radius:999px;background:linear-gradient(135deg,#fff,color-mix(in srgb,var(--accent,#7c5cbf) 34%,#fff));border:1px solid var(--ub,#ddd);color:var(--navy,#333876);font-size:11.5px;font-weight:800;line-height:1.5}
#slotPop .actpop-card.has-patimg{padding:16px 18px 14px}
#slotPop .actpop-card.has-patimg .actpop-formula{margin-top:10px;padding-bottom:10px;font-size:clamp(21px,3.4vw,28px)}
#slotPop .actpop-card.has-patimg .actpop-ex{margin-top:10px}
#slotPop .actpop-card.has-patimg .actpop-ex .g{font-size:clamp(25px,4.2vw,34px)}
#slotPop .actpop-card.has-patimg .actpop-ex .z{font-size:clamp(17px,2.4vw,20px);margin-top:6px}
#slotPop .actpop-card img.patex-img{width:auto;max-width:100%;height:auto;max-height:min(36dvh,calc(94dvh - 575px));margin:10px auto 0}
body.proj-big #slotPop .actpop-card img.patex-img{max-height:min(32dvh,calc(94dvh - 590px))}
@media(max-width:640px){
.patex-img{max-height:28dvh}
.patimg-edit{max-height:18dvh}
#slotPop .actpop-card.has-patimg{padding:16px 12px 14px}
#slotPop .actpop-card img.patex-img{max-height:min(28dvh,calc(94dvh - 515px))}
}
"""

# 綜合活動圖片貼合比例（2026-12-28 使用者：圖片上下好空、彈窗左右好空）：
# 主頁練習圖取消正方形框、彈窗圖取消固定高度，容器跟隨圖片自然比例；
# 彈窗加寬、內距收小，高度上限放寬但保留語序/中文/答案/導覽一屏空間。
SLOT_IMG_FIT_CSS = r"""
html body .slotimg{aspect-ratio:auto!important;height:auto!important;max-height:52dvh!important;width:auto!important;max-width:100%!important;margin:0 auto!important;background:transparent!important;border:0!important}
html body .slotimgcol .empty{aspect-ratio:4/3!important}
#slotPop{padding:10px!important}
html body #slotPop .box{width:min(880px,96vw)!important;max-width:min(880px,96vw)!important;padding:14px 16px 12px!important}
html body #slotPop img{display:block!important;width:auto!important;max-width:100%!important;height:auto!important;max-height:min(54dvh,calc(94dvh - 315px))!important;margin:10px auto 0!important;background:transparent!important;border:0!important;object-fit:contain!important}
#slotPop .qa{margin-top:10px!important}
#slotPop .popnav{margin-top:10px!important}
#slotPop .actpop-card img.patex-img{max-height:min(40dvh,calc(94dvh - 545px))!important}
.patex-img{width:auto!important;max-width:100%!important;height:auto!important}
@media(max-width:640px){
#slotPop{padding:8px!important}
html body #slotPop .box{padding:12px 10px 10px!important}
html body #slotPop img{max-height:min(48dvh,calc(94dvh - 345px))!important;margin-top:8px!important}
#slotPop .actpop-card img.patex-img{max-height:min(32dvh,calc(94dvh - 500px))!important}
html body .slotimg{max-height:44dvh!important}
}
/* 綜合活動彈框：圖片下方顯示情境文字（檔案中的字），看圖也看得出答案依據；圖片讓出高度一屏不捲 */
#slotPop .slotpop-imgtools{display:flex;flex-wrap:wrap;gap:6px;align-items:center;justify-content:center;margin-top:6px}
#slotPop .slotpop-imgtools .imgbtn,#slotPop .slotpop-imgtools button{font-size:13px;padding:5px 12px;border-radius:999px;cursor:pointer}
#slotPop .slotpop-desc{max-width:min(760px,92vw);margin:10px auto 0;padding:10px 14px;border-radius:14px;background:linear-gradient(150deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 10%,#fff));border:1px solid var(--ub,#e3dee9);color:var(--ink,#2f3350);font-size:16.5px;font-weight:700;line-height:1.5;text-align:left;white-space:pre-wrap;box-sizing:border-box}
html body #slotPop .slotpop-img{max-height:min(42dvh,calc(94dvh - 420px))!important}
html body #slotPop .slotpop-img img{position:absolute!important;inset:0!important;width:100%!important;height:100%!important;max-height:100%!important;margin:0!important}
@media(max-width:640px){
#slotPop .slotpop-desc{font-size:15.5px;line-height:1.45;padding:8px 11px;margin-top:7px}
html body #slotPop .slotpop-img{flex-basis:min(34dvh,calc(94dvh - 450px))!important;max-height:min(34dvh,calc(94dvh - 450px))!important}
}
/* 綜合活動彈框：導覽預留高度不遮答案，內容一屏、字級隨高度自動縮小 */
html body #slotPop .box{display:flex!important;flex-direction:column!important;max-height:94dvh!important;overflow:hidden!important}
html body #slotPop .badge2,html body #slotPop .popsecs{flex:0 0 auto!important}
html body #slotPop .actpop-card{flex:1 1 auto!important;min-height:0!important;overflow-y:auto!important;scrollbar-width:none}
html body #slotPop .qa{flex:0 0 auto!important;overflow:visible!important}
html body #slotPop .slotpop-img{flex:1 1 min(42dvh,calc(94dvh - 420px))!important;min-height:0!important;position:relative!important}
html body #slotPop .slotpop-desc{flex:0 0 auto!important}
html body #slotPop .popnav{position:static!important;flex:0 0 auto!important;margin-top:10px!important;padding:0!important}
html body #slotPop .qa .q .g,html body #slotPop .qa .a .g,html body #slotPop .actpop-ex .g{font-size:clamp(22px,min(4.8vw,3.6dvh),36px)!important;line-height:1.45!important}
html body.proj-big #slotPop .qa .q .g,html body.proj-big #slotPop .qa .a .g,html body.proj-big #slotPop .actpop-ex .g{font-size:clamp(28px,min(6vw,5.4dvh),56px)!important}
@media(max-width:640px){html body #slotPop .qa .q .g,html body #slotPop .qa .a .g,html body #slotPop .actpop-ex .g{font-size:clamp(20px,min(6.6vw,3.5dvh),26px)!important}html body.proj-big #slotPop .qa .q .g,html body.proj-big #slotPop .qa .a .g{font-size:clamp(22px,min(7vw,4dvh),30px)!important}}
/* 對話彈框：導覽預留高度不遮字，內容一屏、字級隨高度自動縮小（比照第9冊第4單元綜合活動彈框） */
html body #dlgPop .box{display:flex!important;flex-direction:column!important;max-height:94dvh!important;overflow:hidden!important}
html body #dlgPop .rolepill{flex:0 0 auto!important;align-self:center!important}
html body #dlgPop .g,html body #dlgPop .z{flex:0 1 auto!important;min-height:0!important;overflow-y:auto!important;scrollbar-width:none}
html body #dlgPop .popnav{position:static!important;flex:0 0 auto!important;margin-top:10px!important;padding:0!important}
html body #dlgPop .g{font-size:clamp(23px,min(5.2vw,4.6dvh),44px)!important;line-height:1.45!important}
@media(max-width:640px){html body #dlgPop .g{font-size:clamp(21px,min(7.6vw,4.2dvh),30px)!important}}
"""

JS_COMMON=ROOM_JS+r"""
const FB="__FB__";
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
function confetti(){const cs=getComputedStyle(document.body);const cols=[cs.getPropertyValue('--accent').trim()||'#7c5cbf',cs.getPropertyValue('--c2').trim()||'#d3c2f0','#333876',cs.getPropertyValue('--c1').trim()||'#efe9fb',cs.getPropertyValue('--icon').trim()||'#704dad'];
 for(let i=0;i<70;i++){const d=document.createElement("div");d.className="confetti";
  d.style.left=Math.random()*100+"vw";d.style.background=cols[i%cols.length];
  d.style.animationDuration=(0.9+Math.random()*0.6)+"s";d.style.animationDelay=(Math.random()*.15)+"s";d.style.borderRadius=Math.random()>.5?"50%":"2px";
  document.body.appendChild(d);setTimeout(()=>d.remove(),1800);}}
let _idx=null;
async function imgIndex(){if(_idx)return _idx;
 const r=await fetch(FB+"/imagesIndex.json");const d=await r.json();_idx={};
 Object.values(d||{}).forEach(v=>{(v.names||[]).forEach(n=>{_idx[n]=v.id;});});return _idx;}
const ALIAS={"生病":"生病病","病":"生病病","醫生":"醫生醫師","醫師":"醫生醫師","看醫生":"看醫生就醫","就醫":"看醫生就醫","好像":"好像像","像":"好像像","告訴(我)":"告訴我","(狗)走路":"狗走路","照顧(我)":"照顧我","帶(物品)":"帶","要(確定的表情)":"要","陪(我)去":"陪去","快樂":"快樂開心","開心":"快樂開心","飛盤":"玩飛盤","跑來跑去":"跑到處跑"};
async function vocabImg(word){const idx=await imgIndex();
 const id=idx[word]||idx[ALIAS[word]||""];if(!id)return null;
 const r=await fetch(FB+"/images/"+id+".json");const d=await r.json();
 return d&&(d.data||d.url||null);}
function lightbox(src,cap){const lb=$("#lb");lb.querySelector("img").src=src;
 lb.querySelector(".cap").textContent=cap||"";lb.style.display="flex";}
document.addEventListener("click",e=>{if(e.target.id==="lb")e.target.style.display="none";});
/* 對話角色配色：由單元主色衍生五階深淺（底色/徽章/左邊框粗細），整頁同一色系、說話者仍分得清 */
function roleClass(role,seen){if(!(role in seen)){const pref={"醫生":0,"邀請者":0,"老闆":0,"勸說者":0,"病人":1,"朋友":1,"客人":1,"家人":1,"妹妹":1,"被勸者":1,"我":2,"大家":3};const used=Object.values(seen);let i=pref[role];if(i===undefined||used.includes(i)){i=used.length>=5?Object.keys(seen).length%5:0;while(used.length<5&&used.includes(i))i=(i+1)%5;}seen[role]=i;}return "r"+seen[role];}

/* 雲端圖庫選圖（第7-10冊共用）：重用既有 Firebase 鍵 images/{id}={data:dataURL}、
   imagesIndex/{id}={id,names,src,legacy,book,unit,source,size,hash,updatedAt,library}。
   詞彙套用＝把目前詞彙加入該圖 names（引用，不複製大檔），並從其他圖 names 移除該詞
   避免 word->id 歧義；所有教室共用同一圖庫（既有共用邏輯）。
   練習圖片套用＝把 dataURL 複製一份寫入該教室 bookNunitNImages 分教室 slot 鍵。
   取消/關閉零寫入。縮圖 lazy：捲到才抓 images/{id}（decoding async、同時最多 4 張）。 */
const LIB_BOOK=__BOOK__;
let libEl=null,libState=null,libIO=null;const libCache={},libPending={};let libQueue=[],libActive=0;
function libEsc(s){return String(s==null?"":s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");}
async function libPut(path,val){const r=await fetch(FB+path,{method:"PUT",headers:{"Content-Type":"application/json"},body:JSON.stringify(val)});if(!r.ok)throw new Error("雲端儲存失敗（"+r.status+"）");return r.json();}
async function libFetchIndex(){const r=await fetch(FB+"/imagesIndex.json");if(!r.ok)throw new Error("讀不到圖庫（"+r.status+"）");const d=(await r.json())||{};_idx={};Object.keys(d).forEach(id=>{const v=d[id]||{};v.id=v.id||id;(v.names||[]).forEach(n=>{_idx[n]=v.id;});});return d;}
function libMeta(e){const p=[];if(e.book)p.push("第"+e.book+"冊");if(e.unit)p.push("第"+e.unit+"單元");return p.join("・");}
function libLabel(e){return (e.names&&e.names.length)?e.names.join("、"):(e.src||e.id);}
function libImgData(id){if(libCache[id])return Promise.resolve(libCache[id]);
 return new Promise((res,rej)=>{(libPending[id]=libPending[id]||[]).push({res:res,rej:rej});
  if(!libQueue.includes(id))libQueue.push(id);libPump();});}
function libPump(){while(libActive<4&&libQueue.length){const id=libQueue.shift();
 if(libCache[id]){(libPending[id]||[]).forEach(j=>j.res(libCache[id]));delete libPending[id];continue;}
 libActive++;fetch(FB+"/images/"+id+".json").then(r=>r.json()).then(d=>{const src=d&&(d.data||d.url||null);
  if(src)libCache[id]=src;(libPending[id]||[]).forEach(j=>j.res(src));delete libPending[id];})
 .catch(e=>{(libPending[id]||[]).forEach(j=>j.rej(e));delete libPending[id];})
 .finally(()=>{libActive--;libPump();});}}
function ensureLibPop(){if(libEl)return libEl;
 libEl=document.createElement("div");libEl.id="libPop";libEl.setAttribute("role","dialog");libEl.setAttribute("aria-label","從雲端圖庫選圖");
 libEl.innerHTML='<div class="libbox"><button type="button" class="x libx" aria-label="關閉">✕</button>'
 +'<div class="libhead"><span class="libtitle">從雲端圖庫選</span><span class="libword"></span></div>'
 +'<div class="libsearchrow"><input type="text" class="libsearch" placeholder="搜尋詞彙名稱" aria-label="搜尋圖庫">'
 +'<button type="button" class="libclear">看全部</button></div>'
 +'<div class="libhint"></div><div class="libmain"><div class="libgrid"></div>'
 +'<div class="libprev"><div class="libph libprevph">點一張圖預覽</div><img class="libprevimg" alt="" decoding="async" style="display:none">'
 +'<div class="libpname"></div><div class="libpmeta"></div>'
 +'<div class="libbtns"><button type="button" class="libcancel">取消</button>'
 +'<button type="button" class="primary libapply" disabled>確認套用</button></div>'
 +'<p class="small libmsg" role="status"></p></div></div></div>';
 document.body.appendChild(libEl);
 libEl.querySelector(".libx").onclick=closeLibPicker;
 libEl.querySelector(".libcancel").onclick=closeLibPicker;
 libEl.addEventListener("click",e=>{if(e.target===libEl)closeLibPicker();});
 libEl.querySelector(".libsearch").addEventListener("input",e=>renderLibGrid(e.target.value));
 libEl.querySelector(".libclear").onclick=()=>{const s=libEl.querySelector(".libsearch");s.value="";renderLibGrid("");s.focus();};
 libEl.querySelector(".libapply").onclick=applyLibPick;
 document.addEventListener("keydown",e=>{if(!libEl.classList.contains("open"))return;
  if(e.key==="Escape"){e.stopImmediatePropagation();closeLibPicker();}
  else if(e.key==="ArrowLeft"||e.key==="ArrowRight")e.stopImmediatePropagation();});
 return libEl;}
async function openLibPicker(word,mode,opts){ensureLibPop();
 libState={word:word,mode:mode,entries:[],sel:null,busy:false,
  practice:(opts&&opts.practice)||null,applyCb:(opts&&opts.apply)||null};
 libEl.querySelector(".libword").textContent=mode==="slot"?("練習圖片："+word)
  :mode==="pattern"?("句型例句圖片："+word):("詞彙："+word);
 const s=libEl.querySelector(".libsearch");
 s.value=(libState.practice&&libState.practice.search)||word||"";
 libEl.querySelector(".libmsg").textContent="讀取圖庫中…";
 libEl.querySelector(".libhint").textContent="";
 libEl.querySelector(".libgrid").innerHTML="";
 libEl.querySelector(".libcancel").disabled=false;
 paintLibPrev(null);
 libEl.classList.add("open");
 try{const raw=await libFetchIndex();
  if(!libState||libState.word!==word||libState.mode!==mode)return;
  libState.entries=Object.keys(raw).map(id=>{const e=Object.assign({},raw[id]);e.id=e.id||id;e.names=Array.isArray(e.names)?e.names:[];return e;});
  libEl.querySelector(".libmsg").textContent="";
  renderLibGrid(s.value);
 }catch(e){libEl.querySelector(".libmsg").textContent="失敗："+e.message+"，請檢查網路後再試一次";}}
function openLibPickerVocab(){if(popWord)openLibPicker(popWord,"vocab");}
/* 練習選圖本題優先：metadata category=practice 且 book/unit/section/index
   完全對應目前段落第 K 題者排最前並標「本題圖片」；index 為人讀序號（第1題=1）。
   section：dialogue1/dialogue2/story/pattern1/pattern2。 */
function libPracticeMeta(section,index,label){return {book:LIB_BOOK,unit:U.n,
 section:section,index:index,search:"第"+LIB_BOOK+"冊單元"+U.n+label}; }
function libIsPracticeExact(e){const p=libState&&libState.practice;return !!(p&&e
 &&e.category==="practice"&&Number(e.book)===p.book&&Number(e.unit)===p.unit
 &&e.section===p.section&&Number(e.index)===p.index);}
function openLibPickerSlot(){const sec=["dialogue1","dialogue2","story"][curSlot]||"story";
 const meta=libPracticeMeta(sec,curQ+1,U.slots[curSlot][0]+"第"+(curQ+1)+"題");
 meta.slot=curSlot;openLibPicker(meta.search,"slot",{practice:meta});}
function openLibPickerSlotQ(){const sec=["dialogue1","dialogue2","story"][curSlot]||"story";
 const meta=libPracticeMeta(sec,curQ+1,U.slots[curSlot][0]+"第"+(curQ+1)+"題");
 meta.slot=curSlot;meta.q=curQ;openLibPicker(meta.search,"slot",{practice:meta});}
function libScore(e,q,word){const names=e.names||[];
 if(libIsPracticeExact(e))return 0;
 if(word&&names.includes(word))return 1;
 if(q&&names.includes(q))return 2;
 if(q&&names.some(n=>n.includes(q)))return 3;
 if(q&&(e.src||"").includes(q))return 4;
 return 5;}
function renderLibGrid(q){if(!libState)return;q=(q||"").trim();
 let list=libState.entries.filter(e=>!q||libIsPracticeExact(e)
  ||(e.names||[]).some(n=>n.includes(q))||(e.src||"").includes(q));
 list.sort((a,b)=>libScore(a,q,libState.word)-libScore(b,q,libState.word)||libLabel(a).localeCompare(libLabel(b),"zh-Hant"));
 const total=list.length;list=list.slice(0,150);
 libEl.querySelector(".libhint").textContent=total?("共 "+total+" 張"+(total>150?"，只顯示前 150 張，請縮小搜尋":"")
  +(libState.practice?"・「本題圖片」排最前面，清除搜尋可看全部":"・同名圖片排最前面，清除搜尋可看全部"))
  :"找不到符合的圖片，清除搜尋可看全部圖庫";
 const grid=libEl.querySelector(".libgrid");
 if(libIO)libIO.disconnect();
 grid.innerHTML=list.map(e=>'<button type="button" class="libcard'+(libState.sel&&libState.sel.id===e.id?" sel":"")+'" data-id="'+libEsc(e.id)+'">'
  +'<span class="libph" data-ph="'+libEsc(e.id)+'">載入中…</span>'
  +'<span class="libname">'+libEsc(libLabel(e))+'</span>'
  +(libIsPracticeExact(e)?'<span class="libbadge">本題圖片</span>':"")
  +(libMeta(e)?'<span class="libmeta">'+libEsc(libMeta(e))+'</span>':"")+'</button>').join("");
 grid.querySelectorAll(".libcard").forEach(c=>{c.onclick=()=>selectLibPick(c.dataset.id);});
 libIO=new IntersectionObserver(es=>{es.forEach(en=>{if(!en.isIntersecting)return;libIO.unobserve(en.target);loadLibThumb(en.target);});},{root:grid,rootMargin:"160px"});
 grid.querySelectorAll(".libph").forEach(ph=>libIO.observe(ph));
 grid.scrollTop=0;}
async function loadLibThumb(ph){const id=ph.dataset.ph;
 try{const src=await libImgData(id);if(!ph.isConnected)return;
  if(src){const img=document.createElement("img");img.className="libthumb";img.alt="";img.decoding="async";img.loading="lazy";img.src=src;ph.replaceWith(img);}
  else ph.textContent="尚無圖片";
 }catch(_){if(ph.isConnected)ph.textContent="載入失敗";}}
function paintLibPrev(e){const img=libEl.querySelector(".libprevimg"),ph=libEl.querySelector(".libprevph");
 img.removeAttribute("src");img.style.display="none";ph.style.display="";ph.textContent=e?"載入預覽中…":"點一張圖預覽";
 libEl.querySelector(".libpname").textContent=e?libLabel(e):"";
 libEl.querySelector(".libpmeta").textContent=e?(libMeta(e)
  +(libIsPracticeExact(e)?(libMeta(e)?"・":"")+"本題圖片":"")):"";
 libEl.querySelector(".libapply").disabled=true;}
async function selectLibPick(id){if(!libState||libState.busy)return;
 const e=libState.entries.find(x=>x.id===id);if(!e)return;libState.sel=e;
 libEl.querySelectorAll(".libcard").forEach(c=>c.classList.toggle("sel",c.dataset.id===id));
 paintLibPrev(e);
 const img=libEl.querySelector(".libprevimg"),ph=libEl.querySelector(".libprevph");
 try{const src=await libImgData(id);if(!libState||!libState.sel||libState.sel.id!==id)return;
  if(src){img.src=src;img.style.display="";ph.style.display="none";libEl.querySelector(".libapply").disabled=false;}
  else{ph.textContent="這張圖讀不到圖片資料";ph.style.display="";img.style.display="none";}
 }catch(_){if(libState&&libState.sel&&libState.sel.id===id){ph.textContent="圖片載入失敗，請再點一次";ph.style.display="";img.style.display="none";}}}
async function applyLibPick(){if(!libState||!libState.sel||libState.busy)return;
 const st=libState,e=st.sel;st.busy=true;
 const btn=libEl.querySelector(".libapply"),msg=libEl.querySelector(".libmsg");
 btn.disabled=true;libEl.querySelector(".libcancel").disabled=true;msg.textContent="套用中…";
 try{
  if(st.mode==="pattern"){
   const data=await libImgData(e.id);if(!data)throw new Error("讀不到這張圖片");
   if(!st.applyCb)throw new Error("例句圖片套用方式遺失");
   await st.applyCb(e.id,data);
  }else if(st.mode==="slot"){
   const data=await libImgData(e.id);if(!data)throw new Error("讀不到這張圖片");
   const slotIdx=(st.practice&&typeof st.practice.slot==="number")?st.practice.slot:curSlot;
   const key=(st.practice&&typeof st.practice.q==="number")?slotQImgKey(slotIdx,st.practice.q):slotKeys[slotIdx];
   const list=slotImgList(key);if(!list.includes(data))list.push(data);
   await libPut("/book"+LIB_BOOK+"unit"+U.n+"Images"+ROOM_SUFFIX+"/"+key+".json",list);
   slotImgs[key]=list;renderSlot(curSlot,true);
   if(typeof paintSlotPop==="function"&&typeof slotPopEl!=="undefined"&&slotPopEl
     &&slotPopEl.classList.contains("open"))paintSlotPop();
   const m=$("#slotImgMsg");if(m)m.textContent=(st.practice&&typeof st.practice.q==="number")?"已從圖庫加入本題 ✓":"已從圖庫加入 ✓（本段多張一起顯示）";
  }else{
   const w=st.word,raw=await libFetchIndex();
   const target=Object.assign({},raw[e.id]||e);target.id=e.id;
   target.names=Array.isArray(target.names)?[...target.names]:[];
   if(!target.names.includes(w))target.names.push(w);
   target.updatedAt=Date.now();
   await libPut("/imagesIndex/"+e.id+".json",target);
   for(const oid of Object.keys(raw)){if(oid===e.id)continue;const oe=raw[oid]||{};
    if(Array.isArray(oe.names)&&oe.names.includes(w)){
     const ne=Object.assign({},oe);ne.id=oe.id||oid;ne.names=oe.names.filter(n=>n!==w);ne.updatedAt=Date.now();
     await libPut("/imagesIndex/"+oid+".json",ne);}}
   if(_idx)_idx[w]=e.id;
   const data=await libImgData(e.id);
   if(popWord===w){$("#popbody").innerHTML=(data?'<img src="'+data+'" alt="'+libEsc(w)+'">':'<div class="noimg">尚無圖片</div>')+popTools(w);
    const m=$("#popImgMsg");if(m)m.textContent="已從圖庫套用 ✓";}
   renderVocab();
  }
  st.busy=false;closeLibPicker();
 }catch(err){st.busy=false;btn.disabled=false;libEl.querySelector(".libcancel").disabled=false;
  msg.textContent="失敗："+err.message+"，請再試一次";}}
function closeLibPicker(){if(libState&&libState.busy)return;
 if(libIO)libIO.disconnect();
 libQueue.forEach(id=>{(libPending[id]||[]).forEach(j=>j.res(null));delete libPending[id];});
 libQueue=[];
 if(libEl)libEl.classList.remove("open");libState=null;}
"""


EQUIV={"醫師":"醫生","就醫":"看醫生","像":"好像","病":"生病","開心":"快樂","帶(物品)":"帶","陪(我)去":"陪(我)去"}
BODY={"耳朵","頭","眼睛","喉嚨","手腕","手","肚子"}
COMPOSED={"頭痛":["我 頭痛 一點點。","我頭有點痛。"],"以前":["我 以前 害怕 很。","我以前很害怕。"],
"開心":["我 開心 很。","我很開心。"],"快樂":["我 快樂 很。","我很快樂。"],
"巧克力":["我 巧克力 喜歡。","我喜歡巧克力。"],"學校":["我 學校 去。","我去學校。"],
"冰淇淋":["我 冰淇淋 吃 想。","我想吃冰淇淋。"],"吹泡泡":["我們 吹泡泡 玩。","我們玩吹泡泡。"],
"停電":["今天 晚上 停電。","今天晚上停電。"]}
def example_for(u,word):
    cands=list(u["lesson"])
    for _,exs in u["patterns"]: cands+=exs
    cands+=u["extra"]
    for _,_,qas in u["slots"]:
        for q,a in qas:
            for part in (q,a):
                if "／" in part:
                    g,z=part.split("／",1); cands.append((g.replace("問：","").replace("答：",""),z))
    def toks(g): return [t.strip("，。！？、：；「」『』…") for t in g.split()]
    for key in (word, EQUIV.get(word,"")):
        if not key: continue
        for g,z in cands:
            if key in toks(g): return [g,z]
        for g,z in cands:
            if key in g: return [g,z]
    if word in COMPOSED: return COMPOSED[word]
    if word in BODY: return [f"我 {word} 痛。", f"我{word}痛。"]
    return [f"這 {word}。", f"這是{word}。"]

def esc(s): return s.replace("&","&amp;").replace("<","&lt;")

def _mix(a,b,t):
    """Mix hex color a toward b by fraction t (same-hue shade/tint helper)."""
    pa=[int(a[i:i+2],16) for i in (1,3,5)]; pb=[int(b[i:i+2],16) for i in (1,3,5)]
    return "#%02x%02x%02x"%tuple(round(x+(y-x)*t) for x,y in zip(pa,pb))

def theme(u):
    """總入口截圖色票：一課一色系（1薰衣草 2天藍 3奶油 4蜜桃 5薄荷），整課只用該色系深淺漸層。

    文字深藍 #333876／石板灰 #55657c，圖示跟本課色系深色，不用粉紅點綴，選中底線等
    用本課色系。說話者 r0-r4 是同一色系深淺五階（r0 淺、r1 深、r2 最深、
    r3/r4 虛線邊），主講者一眼分得出來。lav/mint/butter 等舊變數一律
    對應本課色系，不再引入其他色相。
    """
    _fam={'A': ('#2e9e77', '#e0f8ec', '#a9e6c8', '#1f7a5c'), 'B': ('#4a86c5', '#e3f0fd', '#b7d7f5', '#35679e'), 'C': ('#7c5cbf', '#efe9fb', '#d3c2f0', '#5f439e'), 'D': ('#c79a3b', '#fff3d6', '#f3dc9e', '#9c7727'), 'E': ('#e08a57', '#ffece0', '#f8c39c', '#b9683c')}  # A薄荷 B天藍 C薰衣草 D奶油 E蜜桃
    _assign={1: 'C', 2: 'B', 3: 'D', 4: 'E', 5: 'A'}   # 第9冊：1薰衣草 2天藍 3奶油 4蜜桃 5薄荷
    ac, soft, mid, deep = _fam[_assign.get(u.get("n"), "C")]
    d = dict(u)
    d.update(accent=ac, ac=ac, c1=soft, c2=mid,
             ink="#333876", dark="#333876", dim="#55657c",
             muted="#6b7a90", sub="#4b586b",
             line=_mix(ac, "#ffffff", .55), surface=_mix(soft, "#ffffff", .5),
             lav=mid, lavsoft=soft, mint=ac, mintsoft=soft,
             butter=mid, buttersoft=soft,
             accentmid=mid, accentsoft=soft,
             shadow="0 6px 24px rgba(85,101,124,.14)",
             bodybg=f"linear-gradient(160deg,{soft},#ffffff 48%,{_mix(mid, '#ffffff', .45)})")
    for i, (bgt, badget, bdt) in enumerate(
            [(.92, .72, .45), (.78, .45, .05), (.62, .18, .0), (.85, .58, .30), (.70, .32, .05)]):
        d[f"r{i}bg"] = _mix(ac, "#ffffff", bgt)
        d[f"r{i}badge"] = _mix(ac, "#ffffff", badget)
        d[f"r{i}badgetx"] = "#ffffff" if i == 2 else "#333876"
        d[f"r{i}bd"] = _mix(ac, "#ffffff", bdt)
        d[f"r{i}g"] = "#333876"; d[f"r{i}z"] = "#55657c"
    d["rightbg"] = _mix(ac, "#ffffff", .62)
    d["popbg"] = "rgba(51,56,118,.55)"; d["popshadow"] = "rgba(51,56,118,.35)"
    d["cf1"], d["cf2"], d["cf3"], d["cf4"], d["cf5"] = mid, ac, "#333876", soft, deep
    return d

# Muse 單元頁 hero 文案（di-9ce-di-* App.tsx）
UNIT_CN={1:"第一單元",2:"第二單元",3:"第三單元",4:"第四單元",5:"第五單元"}
UNIT_SUB={1:"小狗不想吃東西、也不想走動，我也頭痛發燒……一起用手語說說生病時的症狀，學會表達「不想做」和「做不成」。",
2:"小狗在動物醫院發抖，牠很緊張、很害怕。想起小時候的我，聽到吃藥有點害怕，聽到打針害怕極了；現在長大了，再也不害怕去看醫生。",
3:"小狗最近常拉肚子，醫生叮嚀一定要注意牠的食物。一起用手語說說醫生和媽媽的叮嚀，學會表達「一定要」和「照顧」。",
4:"小狗生病了卻不肯吃藥，我小時候也害怕藥的苦味……一起用手語哄小狗吃藥，學會用「好不好」詢問意願、用「可以」詢問允許。",
5:"小狗病好了，能吃能喝、跑來跑去，又可以陪我去公園玩了！一起用手語說說「沒有辦法做某事」和「陪某人去做某事」。"}
UNIT_PAT={1:"不／不成",2:"幫某人／情緒程度",3:"叮嚀一定要／照顧",4:"好不好／可以",5:"沒有辦法／陪…去"}
UNIT_PATSHORT={1:["句型一・不想做","句型二・做不成"],2:["句型一・幫某人做某事","句型二・情緒與程度"],
3:["句型一・叮嚀一定要","句型二・照顧"],4:["句型一・詢問意願","句型二・詢問允許"],
5:["句型一・沒有辦法做某事","句型二・陪某人去做某事"]}

# 課文可編輯：逐句改手語語序/中文、新增/刪除句子，雲端保存 book9unitNLesson（?room= 分流同劇本）；
# 影片時間依句序對應 U.times[i]，新增句（超出原句數）無影片時間，刪除後後句往前遞補時間。
LESSON_JS=r"""
/* 課文可編輯：逐句改語序/中文、新增/刪除，雲端保存（教室分流同劇本）；
   影片時間依句序對應，新增句無對應時間 */
const LESSON_CLOUD="/book__BOOK__unit"+U.n+"Lesson"+ROOM_SUFFIX+".json";
const LLS="book__BOOK__u"+U.n+"-lesson"+ROOM_SUFFIX;
function lEsc(s){return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");}
function normLesson(a){if(!Array.isArray(a))return null;
 const out=a.map(s=>Array.isArray(s)?{g:String(s[0]||"").trim(),z:String(s[1]||"").trim()}
   :(s&&typeof s==="object"?{g:String(s.g||"").trim(),z:String(s.z||"").trim()}:null))
  .filter(s=>s&&s.g);
 return out.length?out:null;}
const DEFAULT_LESSON=normLesson(U.lesson);
let lessonList=DEFAULT_LESSON.map(s=>({...s})),lessonTs=0,lessonDirty=false,lessonEditing=false,lessonSaveTimer=null;
try{const sv=JSON.parse(localStorage.getItem(LLS)||"null");
 const nl=sv&&normLesson(sv.lesson);
 if(nl){lessonList=nl;lessonTs=sv.ts||0;}}catch(_){}
function lessonIsEdited(){return JSON.stringify(lessonList)!==JSON.stringify(DEFAULT_LESSON);}
function renderLesson(){const lc=$("#lessonCount");if(lc)lc.textContent="課文 "+lessonList.length+" 句";
 const m=$("#lessonMark");if(m)m.textContent=(lessonEditing&&lessonIsEdited())?"（已修改）":"";
 setEditSwitch($("#lessonEditBtn"),"編輯",lessonEditing,"編輯課文");
 if(!lessonEditing){
  $("#lessonBox").innerHTML='<p class="small">點句子放大看・點詞彙看圖片和例句</p>'+lessonList.map((s,i)=>{
   const vid=i<U.times.length?'<button onclick="playSentence('+i+')">▶ 影片</button>'
    :'<button disabled title="新增的句子沒有對應的影片時間">無影片時間</button>';
   return '<div class="sent sent-click" data-sent="'+i+'" onclick="sentCardClick(event,'+i+')" title="點句子放大看"><div style="flex:1"><div class="g">'+glossHtml(s.g)+'</div>'
    +(s.z?'<div class="z">'+lEsc(s.z)+'</div>':"")+'</div>'+vid+'</div>';}).join("");
  if(sentPopIdx>=0)renderSentPop();
  if(typeof refreshVidPopText==="function")refreshVidPopText();
  return;}
 $("#lessonBox").innerHTML='<p class="small">編輯模式：全部句子列出，改完把「編輯」開關關閉</p>'+lessonList.map((s,i)=>{
  const vid=i<U.times.length?'<button onclick="playSentence('+i+')">▶ 影片</button>'
   :'<button disabled title="新增的句子沒有對應的影片時間">無影片時間</button>';
  return '<div class="sent"><div style="flex:1">'
   +'<input type="text" data-lesson="'+i+':g" value="'+lEsc(s.g)+'" placeholder="手語語序" oninput="lessonText('+i+',\'g\',this.value,true)" onchange="lessonText('+i+',\'g\',this.value)">'
   +'<input type="text" data-lesson="'+i+':z" value="'+lEsc(s.z)+'" placeholder="中文翻譯（可留空）" oninput="lessonText('+i+',\'z\',this.value,true)" onchange="lessonText('+i+',\'z\',this.value)"></div>'
   +'<div>'+vid+'<button onclick="delLesson('+i+')" title="刪除這一句">✕</button></div></div>';}).join("")
  +'<div class="ordedit"><b style="color:var(--dark)">新增一句（加在課文最後）</b>'
   +'<label>手語語序</label><input type="text" id="newLessonG" placeholder="例：我 狗 一起 玩。">'
   +'<label>中文翻譯（可留空）</label><input type="text" id="newLessonZ" placeholder="例：我和小狗一起玩。">'
   +'<div style="margin-top:10px"><button class="primary" onclick="addLesson()">＋新增這一句</button></div>'
   +'<p class="small">影片時間依句序對應：原有句子改文字不影響播放；新增的句子沒有對應影片時間；刪掉一句，後面的句子會往前遞補時間。</p></div>';}
function saveLesson(note){lessonDirty=true;lessonTs=Date.now();
 try{localStorage.setItem(LLS,JSON.stringify({lesson:lessonList.map(s=>[s.g.trim(),s.z.trim()]),ts:lessonTs}));}catch(_){}
 const msg=$("#lessonMsg");if(msg)msg.textContent=(note?note+"・":"")+"保存到雲端中…";
 clearTimeout(lessonSaveTimer);
 lessonSaveTimer=setTimeout(async()=>{const payload={lesson:lessonList.map(s=>[s.g.trim(),s.z.trim()]),ts:lessonTs};
  try{await fbPut(LESSON_CLOUD,payload);
   if(msg)msg.textContent=(note?note+"・":"")+"✓ 已保存";
  }catch(e){if(msg)msg.textContent=(note?note+"・":"")+"已保存（本機，雲端失敗，連上網路後再改一次就會同步）";}},600);}
async function loadLessonCloud(){try{const d=await roomCloudData(FB+LESSON_CLOUD);
  if(lessonDirty)return; /* user already edited: keep theirs, saveLesson will push */
  const nl=d&&normLesson(d.lesson);
  if(nl){if((d.ts||0)>=lessonTs){lessonList=nl;lessonTs=d.ts||0;
    try{localStorage.setItem(LLS,JSON.stringify({lesson:lessonList.map(s=>[s.g.trim(),s.z.trim()]),ts:lessonTs}));}catch(_){}
    renderLesson();const msg=$("#lessonMsg");if(msg&&lessonIsEdited())msg.textContent="已載入雲端課文 ✓";}
   else saveLesson(); /* local newer (offline edits): push up */}
  else if(lessonTs)saveLesson(); /* nothing in cloud yet: upload local */
 }catch(e){}}
function toggleLessonEdit(){
 if(lessonEditing){/* 完成編輯：先同步欄位（失焦 change 不重繪、不移位按鈕），驗證後一次存檔關閉 */
  document.querySelectorAll("[data-lesson]").forEach(inp=>{const[i,k]=inp.dataset.lesson.split(":");if(lessonList[+i])lessonList[+i][k]=inp.value;});
  if(lessonList.some(x=>!x.g.trim())){const msg=$("#lessonMsg");if(msg)msg.textContent="手語語序不能空白，請補上再關閉編輯開關";return;}
  lessonList.forEach(x=>{x.g=x.g.trim();x.z=x.z.trim();});
  lessonEditing=false;renderLesson();saveLesson();return;}
 closeSentPop();if(typeof closeVidPop==="function")closeVidPop();lessonEditing=true;renderLesson();}
function lessonText(i,k,v,live){
 if(live){/* 邊打邊存，不重繪（重繪會閃爍、移位完成編輯按鈕使點擊遺失） */
  if(lessonList[i][k]===v)return;lessonList[i][k]=v;
  const m=$("#lessonMark");if(m)m.textContent=(lessonEditing&&lessonIsEdited())?"（已修改）":"";
  if(k==="g"&&!v.trim())return; /* 暫時空白不存，避免重載遺失該句；完成編輯時驗證 */
  saveLesson();return;}
 /* 失焦：只同步去頭尾空白，不重繪、不改訊息，按鈕位置不變、點擊不遺失 */
 const t=v.trim();if(lessonList[i][k].trim()===t){lessonList[i][k]=t;return;}
 lessonList[i][k]=t;if(k==="g"&&!t)return;saveLesson();}
function delLesson(i){if(lessonList.length<=1){const msg=$("#lessonMsg");if(msg)msg.textContent="課文至少保留一句喔";return;}
 lessonList.splice(i,1);renderLesson();saveLesson("已刪除一句");}
function addLesson(){const g=$("#newLessonG").value.trim(),z=$("#newLessonZ").value.trim();
 if(!g){const msg=$("#lessonMsg");if(msg)msg.textContent="請先輸入新增句子的手語語序";return;}
 lessonList.push({g:g,z:z});renderLesson();saveLesson("已新增一句");}
function resetLesson(){if(!confirmRestore("課文"))return false;lessonList=DEFAULT_LESSON.map(s=>({...s}));renderLesson();saveLesson("已還原預設課文");return true;}

/* 課文句子彈窗：點句子卡放大（點詞彙/影片鈕不觸發），上一句/下一句/滑動/方向鍵切換；
   詞彙彈窗 z-index 較高疊在上面，關閉後回到句子彈窗；編輯模式不開彈窗 */
let sentPopIdx=-1;
function sentPopOpen(){const p=$("#sentPop");return !!(p&&p.style.display==="grid");}
function openSentPop(i){if(lessonEditing||!lessonList.length)return;
 sentPopIdx=Math.max(0,Math.min(i,lessonList.length-1));
 renderSentPop();$("#sentPop").style.display="grid";}
function closeSentPop(){sentPopIdx=-1;const p=$("#sentPop");if(p)p.style.display="none";}
function renderSentPop(){if(sentPopIdx<0)return;
 if(sentPopIdx>=lessonList.length)sentPopIdx=lessonList.length-1;
 const s=lessonList[sentPopIdx];if(!s)return;
 $("#sentPopBadge").textContent="課文第 "+(sentPopIdx+1)+" 句";
 $("#sentPopG").innerHTML=glossHtml(s.g);
 const z=$("#sentPopZ"),hide=(typeof zhHidden!=="undefined"&&zhHidden);
 z.textContent=s.z||"";z.style.display=(!s.z||hide)?"none":"block";
 const v=$("#sentPopVideo");
 if(sentPopIdx<U.times.length){v.disabled=false;v.textContent="▶ 影片";}
 else{v.disabled=true;v.textContent="無影片時間";}
 $("#sentPopCount").textContent="第 "+(sentPopIdx+1)+" / 共 "+lessonList.length+" 句";
 $("#sentPopPrev").disabled=sentPopIdx<=0;
 $("#sentPopNext").disabled=sentPopIdx>=lessonList.length-1;
 const bx=$("#sentPop .box");if(bx)bx.scrollTop=0;}
function navSentPop(d){if(!sentPopOpen())return;
 const i=sentPopIdx+d;if(i<0||i>=lessonList.length)return;
 sentPopIdx=i;renderSentPop();}
function sentCardClick(e,i){if(lessonEditing)return;
 if(e.target.closest(".tok,button,input,a,label,textarea,select"))return;
 openSentPop(i);}
function playSentPopVideo(){if(sentPopIdx>=0)playSentence(sentPopIdx,true);}
document.addEventListener("keydown",e=>{if(!sentPopOpen())return;
 const vdp=$("#vidPop");if(vdp&&vdp.style.display==="grid")return; /* 影片彈窗開著時由它處理 */
 const vp=$("#pop");if(vp&&vp.style.display==="grid")return; /* 詞彙彈窗開著時由它處理，關閉後回句子彈窗 */
 const t=e.target;if(t&&(t.tagName==="INPUT"||t.tagName==="TEXTAREA"||t.isContentEditable))return;
 if(e.key==="Escape"){closeSentPop();e.stopImmediatePropagation();}
 else if(e.key==="ArrowLeft")navSentPop(-1);
 else if(e.key==="ArrowRight")navSentPop(1);});
(function(){let tx=null,ty=null;const p=$("#sentPop");if(!p)return;
 p.addEventListener("touchstart",e=>{const t=e.changedTouches[0];tx=t.clientX;ty=t.clientY;},{passive:true});
 p.addEventListener("touchend",e=>{if(tx===null)return;const t=e.changedTouches[0];
  const dx=t.clientX-tx,dy=t.clientY-ty;tx=ty=null;
  if(Math.abs(dx)>56&&Math.abs(dx)>Math.abs(dy)*1.6)navSentPop(dx<0?1:-1);},{passive:true});})();
renderLesson();loadLessonCloud();
"""

# 句型可編輯：名稱/公式/範例（手語語序+中文）可改、範例可新增/刪除，
# 雲端保存 bookNunitNPatterns（逐句型存 title/formula/examples/ts，還原寫 tombstone，
# 保存前逐句型合併 ts 較新者勝，兩位老師改不同句型不互蓋；?room= 分流同課文）。
PATTERN_JS=r"""
/* 句型可編輯：名稱/公式/範例可改、範例新增/刪除，雲端保存（教室分流同課文） */
const PAT_CLOUD="/book__BOOK__unit"+U.n+"Patterns"+ROOM_SUFFIX+".json";
const PAT_LS="book__BOOK__u"+U.n+"-patterns"+ROOM_SUFFIX;
const PAT_CN=["句型一","句型二","句型三","句型四"];
function normPattern(v){if(!v||typeof v!=="object"||v.deleted)return null;
 const formula=String(v.formula||"").trim();if(!formula)return null;
 /* 例句圖片：雲端存 {g,z,imgId}（imgId=雲端圖庫引用，不複製大檔）；
    舊資料 [g,z] 或 [g,z,imgId] 皆相容，內部統一 [g,z] / [g,z,imgId] */
 const examples=(Array.isArray(v.examples)?v.examples:[]).map(e=>{
   let g="",z="",imgId="";
   if(Array.isArray(e)){g=e[0];z=e[1];imgId=e[2]||"";}
   else if(e&&typeof e==="object"){g=e.g;z=e.z;imgId=e.imgId||"";}
   else return null;
   g=String(g||"").trim();z=String(z||"").trim();imgId=String(imgId||"").trim();
   if(!/^[A-Za-z0-9_-]{1,80}$/.test(imgId))imgId="";
   return imgId?[g,z,imgId]:[g,z];})
  .filter(e=>e&&e[0]);
 if(!examples.length)return null;
 return {title:String(v.title||"").trim(),formula:formula,examples:examples};}
const DEFAULT_PATTERNS=U.patterns.map((p,i)=>{
 let t=((U.patShort||[])[i]||"").replace(/^句型[一二三四]・/,"");
 if(/^句型[一二三四]$/.test(t))t="";
 return {title:t,formula:p[0],examples:p[1].map(e=>[e[0],e[1]||""])};});
let patList=DEFAULT_PATTERNS.map(p=>({title:p.title,formula:p.formula,examples:p.examples.map(e=>[...e])}));
let patEdited={},curPat=0,patEditing=false,patMsg="",patSaveTimer=null,patDirty={},patCloudTs=0,patDraftG="",patDraftZ="";
try{patEdited=JSON.parse(localStorage.getItem(PAT_LS)||"{}")||{};}catch(_){patEdited={};}
function patEntryValid(e){return !!(e&&(e.deleted||normPattern(e)));}
function applyPatEdited(){patList=DEFAULT_PATTERNS.map(p=>({title:p.title,formula:p.formula,examples:p.examples.map(e=>[...e])}));
 DEFAULT_PATTERNS.forEach((_,i)=>{const e=patEdited[i];const np=e&&normPattern(e);if(np)patList[i]=np;});}
applyPatEdited();
function patIsEdited(i){return JSON.stringify(patList[i])!==JSON.stringify(DEFAULT_PATTERNS[i]);}
function persistPatterns(){try{localStorage.setItem(PAT_LS,JSON.stringify(patEdited));}catch(_){}}
/* 句型例句圖片：主頁/彈窗例句上方顯示，contain 不裁、無圖不佔版面；
   lazy 載入（主頁捲到才抓、彈窗立即抓），直接 images/{id} 並用 libCache 快取，
   讀不到就移除元素（不顯示破圖、不留空位）。 */
function patImgHtml(e,cls){return (e&&e[2])
 ?'<img class="patex-img'+(cls?" "+cls:"")+'" data-pat-img="'+lEsc(e[2])
  +'" alt="" loading="lazy" decoding="async" hidden>':"";}
async function patImgData(id){if(libCache[id])return libCache[id];
 const r=await fetch(FB+"/images/"+id+".json");if(!r.ok)return null;
 const d=await r.json();const src=d&&(d.data||d.url||null);
 if(src)libCache[id]=src;return src;}
function hydratePatImgs(root,now){if(!root)return;
 root.querySelectorAll("img[data-pat-img]").forEach(img=>{
  const load=async()=>{try{const src=await patImgData(img.dataset.patImg);
    if(!img.isConnected)return;
    if(src){img.src=src;img.hidden=false;}else img.remove();
   }catch(_){if(img.isConnected)img.remove();}};
  if(now||typeof IntersectionObserver==="undefined"){load();return;}
  /* img 本身 hidden（display:none）不會被 IO 偵測，改觀察父容器；
     父容器已在畫面附近就直接載入，其餘捲到才載入（lazy） */
  const host=img.closest(".patex,.ordedit,.actpop-card")||img;
  const r=host.getBoundingClientRect();
  if(r.height&&r.bottom>-240&&r.top<window.innerHeight+240){load();return;}
  const io=new IntersectionObserver(es=>{es.forEach(en=>{
   if(en.isIntersecting){io.disconnect();load();}});},{rootMargin:"240px"});
  io.observe(host);});}
function patPracticeMeta(j){return libPracticeMeta("pattern"+(curPat+1),j+1,
 (PAT_CN[curPat]||("句型"+(curPat+1)))+"第"+(j+1)+"句");}
function openLibPickerPattern(j){const p=curPat,meta=patPracticeMeta(j);
 openLibPicker(meta.search,"pattern",{practice:meta,apply:async(id,data)=>{
  const ex=patList[p]&&patList[p].examples[j];
  if(!ex)throw new Error("找不到這一句例句");
  ex[2]=id;if(data)libCache[id]=data;curPat=p;
  savePattern("已套用例句圖片");renderPattern(p);
  if(typeof paintSlotPop==="function"&&typeof slotPopEl!=="undefined"&&slotPopEl
    &&slotPopEl.classList.contains("open"))paintSlotPop();}});}
/* 上傳壓縮比照圖庫規則：長邊 ≤900px、檔案 ≤120KB（逐步降品質/尺寸） */
function compressPracticeImg(f){return new Promise((res,rej)=>{
 const url=URL.createObjectURL(f);const im=new Image();
 im.onload=()=>{URL.revokeObjectURL(url);
  let sc=Math.min(1,900/Math.max(im.width,im.height));
  for(let round=0;round<8;round++){
   const c=document.createElement("canvas");
   c.width=Math.max(1,Math.round(im.width*sc));
   c.height=Math.max(1,Math.round(im.height*sc));
   c.getContext("2d").drawImage(im,0,0,c.width,c.height);
   for(const q of [0.82,0.72,0.62,0.52,0.42]){
    const data=c.toDataURL("image/jpeg",q);
    const bytes=Math.floor((data.length-data.indexOf(",")-1)*3/4);
    if(bytes<=120*1024){res(data);return;}}
   sc*=0.82;}
  rej(new Error("圖片太大，壓縮後仍超過 120KB"));};
 im.onerror=()=>{URL.revokeObjectURL(url);rej(new Error("讀不到這張圖片"));};
 im.src=url;});}
async function uploadPatImg(inp,j){const f=inp.files[0];inp.value="";
 if(!f)return;const p=curPat,meta=patPracticeMeta(j);
 patMsg="例句圖片上傳中…";const m0=$("#patMsg");if(m0)m0.textContent=patMsg;
 try{const data=await compressPracticeImg(f);
  const id="im"+Date.now().toString(36)+Math.random().toString(36).slice(2,8);
  await libPut("/images/"+id+".json",{data:data});
  await libPut("/imagesIndex/"+id+".json",{id:id,names:[meta.search],
   src:meta.search+".jpg",legacy:false,book:LIB_BOOK,unit:U.n,
   category:"practice",section:meta.section,index:meta.index,
   source:"practice-upload",size:data.length,updatedAt:Date.now(),library:true});
  const ex=patList[p]&&patList[p].examples[j];
  if(!ex)throw new Error("找不到這一句例句");
  ex[2]=id;libCache[id]=data;curPat=p;
  savePattern("已上傳例句圖片");renderPattern(p);
 }catch(e){patMsg="例句圖片上傳失敗："+e.message+"，請再試一次";
  const m=$("#patMsg");if(m)m.textContent=patMsg;}}
function removePatImg(j){const ex=patList[curPat].examples[j];
 if(!ex||!ex[2])return;ex.length=2;
 savePattern("已移除例句圖片");renderPattern(curPat);}
function renderPatBtns(){$("#patternBtns").innerHTML=patList.map((p,i)=>
 '<button'+(i===curPat?' class="sel"':"")+' onclick="switchPattern('+i+')">'
 +(PAT_CN[i]||("句型"+(i+1)))+(p.title?"・"+lEsc(p.title):"")+'</button>').join("")
 +'<button class="pat-tool edit-switch" id="patEditBtn" role="switch" aria-checked="'+(patEditing?"true":"false")
 +'" aria-label="編輯句型開關，目前'+(patEditing?"編輯中":"未編輯")+'" onclick="togglePatEdit()">'
 +editSwitchHtml("編輯",patEditing)+'</button>'
 +'<button class="pat-tool" onclick="resetPattern()">還原預設</button>';}
function renderPattern(i){curPat=i;renderPatBtns();const p=patList[i];
 let h='<div class="task-head"><h3 class="pathead" style="margin:0">'
  +(p.title?lEsc(p.title)+"：":"")+lEsc(p.formula)
  +' <span class="small" id="patMark">'+((patEditing&&patIsEdited(i))?"（已修改）":"")+'</span></h3></div>'
  +'<div class="patmsg" id="patMsg">'+lEsc(patMsg)+'</div>';
 if(patEditing){
  h+='<div class="ordedit"><b style="color:var(--dark)">編輯'+(PAT_CN[i]||"句型")+'</b>'
   +'<label>句型名稱（可留空）</label><input type="text" value="'+lEsc(p.title)
   +'" placeholder="例：幫某人做某事" oninput="patField(\'title\',this.value,true)" onchange="patField(\'title\',this.value)">'
   +'<label>句型公式</label><input type="text" value="'+lEsc(p.formula)
   +'" placeholder="例：人＋幫某人＋做某事" oninput="patField(\'formula\',this.value,true)" onchange="patField(\'formula\',this.value)">'
   +p.examples.map((e,j)=>'<label>範例 '+(j+1)+' 手語語序</label>'
     +'<input type="text" value="'+lEsc(e[0])+'" oninput="patExample('+j+',\'g\',this.value,true)" onchange="patExample('+j+',\'g\',this.value)">'
     +'<label>範例 '+(j+1)+' 中文翻譯（可留空）</label>'
     +'<input type="text" value="'+lEsc(e[1])+'" oninput="patExample('+j+',\'z\',this.value,true)" onchange="patExample('+j+',\'z\',this.value)">'
     +patImgHtml(e,"patimg-edit")
     +'<div class="patimgtools"><button type="button" onclick="openLibPickerPattern('+j+')">從雲端圖庫選</button>'
     +'<label class="imgbtn">上傳圖片<input type="file" accept="image/*" hidden onchange="uploadPatImg(this,'+j+')"></label>'
     +'<button type="button" onclick="removePatImg('+j+')"'+(e[2]?"":" disabled")+'>移除圖片</button>'
     +'<button onclick="delPatExample('+j+')" title="刪除這個範例">✕ 刪除範例 '+(j+1)+'</button></div>').join("")
   +'<label>新增範例手語語序</label><input type="text" id="newPatG" value="'+lEsc(patDraftG)+'" oninput="patDraftG=this.value" placeholder="例：我 幫(你) 打掃。">'
   +'<label>新增範例中文翻譯（可留空）</label><input type="text" id="newPatZ" value="'+lEsc(patDraftZ)+'" oninput="patDraftZ=this.value" placeholder="例：我幫你打掃。">'
   +'<div style="margin-top:10px"><button class="primary" onclick="addPatExample()">＋新增範例</button></div>'
   +'<p class="small">邊打字邊自動保存到雲端，其他裝置重新整理就會看到；用 ?room= 分流時各教室句型獨立保存。</p></div>';
 }else{
  h+=p.examples.map(e=>'<div class="patex">'+patImgHtml(e)+'<div class="g">'+lEsc(glossSep(e[0]))+'</div>'
   +(e[1]?'<div class="z">'+lEsc(e[1])+'</div>':"")+'</div>').join("");
 }
 $("#patterns").innerHTML=h;hydratePatImgs($("#patterns"));}
function switchPattern(i){patEditing=false;patMsg="";patDraftG="";patDraftZ="";renderPattern(i);}
function togglePatEdit(){
 if(patEditing){const p=patList[curPat];p.title=p.title.trim();p.formula=p.formula.trim();
  p.examples.forEach(e=>{e[0]=e[0].trim();e[1]=e[1].trim();});
  patEditing=false;patMsg="";renderPattern(curPat);savePattern();return;}
 patEditing=true;patMsg="";renderPattern(curPat);}
function savePattern(note){const i=curPat;patDirty[i]=true;
 const ts=Math.max(Date.now(),((patEdited[i]||{}).ts||0)+1,patCloudTs+1);
 patEdited[i]=patIsEdited(i)
  ?{title:patList[i].title,formula:patList[i].formula,
    examples:patList[i].examples.map(e=>e[2]?{g:e[0],z:e[1],imgId:e[2]}:{g:e[0],z:e[1]}),ts:ts}
  :{deleted:true,ts:ts};
 persistPatterns();patMsg=(note?note+"・":"")+"保存到雲端中…";
 const _el=$("#patMsg");if(_el)_el.textContent=patMsg;
 const _mk=$("#patMark");if(_mk)_mk.textContent=(patEditing&&patIsEdited(i))?"（已修改）":"";
 renderPatBtns();
 clearTimeout(patSaveTimer);
 patSaveTimer=setTimeout(()=>syncPatterns(note),600);}
function mergePatterns(cloud){let localNewer=false;const out={};
 DEFAULT_PATTERNS.forEach((_,i)=>{
  const c=cloud?cloud[i]:null,l=patEdited[i];
  const cv=patEntryValid(c)?c:null,lv=patEntryValid(l)?l:null;
  if(cv)patCloudTs=Math.max(patCloudTs,cv.ts||0);
  /* 本次開啟後老師改過的句型以本機為準，慢回來的雲端舊資料不能蓋掉 */
  if(lv&&(patDirty[i]||!cv||(lv.ts||0)>(cv.ts||0))){out[i]=lv;localNewer=true;}
  else if(cv)out[i]=cv;});
 return {merged:out,localNewer:localNewer};}
async function syncPatterns(note){try{const cloud=(await roomCloudData(FB+PAT_CLOUD))||{};const m=mergePatterns(cloud);
  patEdited=m.merged;applyPatEdited();persistPatterns();
  if(m.localNewer)await fbPut(PAT_CLOUD,patEdited);
  patMsg=(note?note+"・":"")+"✓ 已保存";
 }catch(e){patMsg=(note?note+"・":"")+"已保存（本機，雲端失敗，連上網路後再改一次就會同步）";}
 renderPatBtns();const el=$("#patMsg");if(el)el.textContent=patMsg;
 if(!patEditing)renderPattern(curPat);}
async function loadPatternsCloud(){try{const cloud=(await roomCloudData(FB+PAT_CLOUD))||{};const m=mergePatterns(cloud);
  patEdited=m.merged;applyPatEdited();persistPatterns();
  if(m.localNewer){try{await fbPut(PAT_CLOUD,patEdited);}catch(_){}}
  renderPatBtns();if(!patEditing)renderPattern(curPat);
 }catch(_){}}
function patField(k,v,live){
 if(live){if(k==="formula"&&!v.trim())return;
  if(patList[curPat][k]===v)return;
  patList[curPat][k]=v;savePattern();return;}
 v=v.trim();
 if(k==="formula"&&!v){patMsg="句型公式不能空白，這一項沒有改";const e=$("#patMsg");if(e)e.textContent=patMsg;return;}
 if(patList[curPat][k].trim()===v){patList[curPat][k]=v;return;}
 patList[curPat][k]=v;savePattern();}
function patExample(j,k,v,live){const idx=k==="g"?0:1;
 if(live){if(k==="g"&&!v.trim())return;
  if(patList[curPat].examples[j][idx]===v)return;
  patList[curPat].examples[j][idx]=v;savePattern();return;}
 v=v.trim();
 if(k==="g"&&!v){patMsg="範例手語語序不能空白，這一句沒有改";const e=$("#patMsg");if(e)e.textContent=patMsg;return;}
 if(patList[curPat].examples[j][idx].trim()===v){patList[curPat].examples[j][idx]=v;return;}
 patList[curPat].examples[j][idx]=v;savePattern();}
function delPatExample(j){if(patList[curPat].examples.length<=1){
  patMsg="範例至少保留一句喔";renderPattern(curPat);return;}
 patList[curPat].examples.splice(j,1);savePattern("已刪除範例");renderPattern(curPat);}
function addPatExample(){const g=$("#newPatG").value.trim(),z=$("#newPatZ").value.trim();
 if(!g){patMsg="請先輸入新增範例的手語語序";renderPattern(curPat);return;}
 patList[curPat].examples.push([g,z]);patDraftG="";patDraftZ="";savePattern("已新增範例");renderPattern(curPat);}
function resetPattern(){if(!confirmRestore("句型"))return false;const d=DEFAULT_PATTERNS[curPat];
 patList[curPat]={title:d.title,formula:d.formula,examples:d.examples.map(e=>[...e])};
 savePattern("已還原預設句型");renderPattern(curPat);}
renderPattern(0);loadPatternsCloud();
"""

def unit_page(u):
    data={k:u[k] for k in ("n","title","video","start","times","lesson","vocab","patterns","slots","task_title","cats","script","extra")}
    data["rules"]=RULES.get(u["n"],[])
    data["patShort"]=UNIT_PATSHORT[u["n"]]
    data["examples"]={w:example_for(u,w) for w in u["vocab"]}
    lesson_js=LESSON_JS.replace("__BOOK__","9")
    pattern_js=PATTERN_JS.replace("__BOOK__","9")
    if True:
        # 全單元比照單元1模板（2026-12-27 使用者：以單元1為模板，其他單元
        # 格式/字體/排版完全相同）：多餘說明刪除，保存/錯誤訊息與欄位標籤保留。
        for _note in ('<p class="small">點句子放大看・點詞彙看圖片和例句</p>',
                      '<p class="small">編輯模式：全部句子列出，改完把「編輯」開關關閉</p>',
                      '<p class="small">影片時間依句序對應：原有句子改文字不影響播放；新增的句子沒有對應影片時間；刪掉一句，後面的句子會往前遞補時間。</p>'):
            assert _note in lesson_js,_note
            lesson_js=lesson_js.replace(_note,"")
        _pat_note='<p class="small">邊打字邊自動保存到雲端，其他裝置重新整理就會看到；用 ?room= 分流時各教室句型獨立保存。</p>'
        assert _pat_note in pattern_js
        pattern_js=pattern_js.replace(_pat_note,"")
    unit1_lesson_js=UNIT1_LESSON_GLOSS_JS
    # 全冊字體、按鍵框與格式一致：以單元1為準（單元1比照第8冊單元1）
    css=(CSS%theme(u))+PASTEL_CSS+VOCAB_POP_FIT_CSS+UNIT_HERO_CSS+EDIT_SWITCH_CSS+UNIT1_VIDEO_CSS+BUTTON_MATCH_CSS+UNIT1_PATTERN_CSS+UNIT1_LESSON_FONT_CSS+UNIT1_POP_CSS+POPUP_FONT_CSS+UNIT1_TASK_CSS+UNIT1_ORDER_CSS+LIB_CSS+PAT_IMG_CSS+SLOT_IMG_FIT_CSS+UNIT_BG_CSS
    unit_js=EDIT_SWITCH_JS+UNIT_BADGE_JS+UNIT1_STATE_JS
    hero_tag=""
    lesson_en=""  # 全單元刪英文標籤（2026-12-27）
    # 全單元：Google Drive 按鈕移入影片占位框；字體/按鍵框比照第8冊單元1
    drive_url=f"https://drive.google.com/file/d/{u['video']}/view"
    vph_text=""
    vph_inner=(f'{vph_text}'
               f'<a class="drive-in-ph" href="{drive_url}" target="_blank" rel="noopener">'
               f'<button type="button" class="vid-btn">在 Google Drive 開啟</button></a>')
    vid_btns=(f'<div class="vid-btns"><button class="primary vid-btn" onclick="openVidPop(\'lesson\')">▶ 觀看課文影片</button>\n'
              f'<button class="vid-btn" onclick="openVidPop(\'start\')">▶ 從頭播放（含詞彙教學）</button></div>')
    # 單元1：課文三鈕與「課文」標題同一橫列（訊息/已修改標記落到第二列右側）；
    # 其他單元維持原結構字串不變。
    lesson_head=('<section id="lesson"><div class="task-head lesson-head"><div class="sec-head"><h2>課文</h2></div>'
                     '<div class="task-btns lesson-btns"><button id="hideBtn" class="u1-switch" role="switch" aria-checked="true" aria-label="中文翻譯顯示開關，目前顯示" onclick="toggleZh()"><span class="u1-sw-lab">中文</span><span class="u1-sw-track" aria-hidden="true"><span class="u1-sw-knob"></span></span><span class="u1-sw-state">顯示</span></button>'
                     '<button id="lessonEditBtn" class="u1-switch" role="switch" aria-checked="false" aria-label="編輯課文開關，目前未編輯" onclick="toggleLessonEdit()"><span class="u1-sw-lab">編輯</span><span class="u1-sw-track" aria-hidden="true"><span class="u1-sw-knob"></span></span><span class="u1-sw-state">關</span></button>'
                     '<button id="lessonResetBtn" onclick="resetLesson()">還原預設</button></div>'
                     '<span class="small" id="lessonMark"></span><span class="small" id="lessonMsg"></span></div>')
    # 單元1（2026-12-27 使用者打叉指定，只套單元1）：刪除影片/課文/語序說明段；
    # 詞彙編輯/還原移到標題同一橫列。英文標籤全單元刪除（同日指定）。
    # （2026-12-27 後續：單元1其餘說明段也已刪除，見下方 video_note 等變數。）
    video_en=""; video_desc=""; lesson_desc=""; act_en=""; order_desc=""
    vocab_head=('<section id="vocab"><div class="task-head vocab-head"><div class="sec-head"><h2>手語詞彙</h2></div>'
                    '<div class="task-btns vocab-btns"><button id="vocabEditBtn" class="edit-switch" role="switch" aria-checked="false" aria-label="編輯詞彙開關，目前未編輯" onclick="toggleVocabEdit()"><span class="es-lab">編輯詞彙</span><span class="es-track" aria-hidden="true"><span class="es-knob"></span></span><span class="es-state">關</span></button>'
                    '<button onclick="resetVocab()">還原預設</button></div>'
                    '<span class="small" id="vocabMark"></span><span class="small" id="vocabMsg"></span></div>')
    # 單元1詞彙彈窗（2026-12-27 使用者紅框指定，只套單元1）：例句「編輯」開關與
    # 「還原預設」移到與「更換圖片」同一橫列，例句列只留「例句」標籤；
    # 兩鈕由 popTools() 與更換圖片同列產生，重建（換詞/圖片載入/上傳後）時
    # 依 exEditing 還原開關狀態，不會編輯中卻顯示「關」。其他單元維持原結構。
    pop_ex_head=""
    pop_exedit_style="display: none"  # 有空格：全冊 :has 隱藏例句規則才不會誤藏
    pop_tools_extra=("'+'<button id=\"popExEditBtn\" class=\"edit-switch\" role=\"switch\" aria-checked=\"'+(exEditing?\"true\":\"false\")+'\" "
                         "aria-label=\"編輯例句開關，目前'+(exEditing?\"編輯中\":\"未編輯\")+'\" onclick=\"toggleExampleEdit()\">"
                         "<span class=\"es-lab\">編輯</span><span class=\"es-track\" aria-hidden=\"true\"><span class=\"es-knob\"></span></span>"
                         "<span class=\"es-state\">'+(exEditing?\"開\":\"關\")+'</span></button>"
                         "<button onclick=\"resetExample()\">還原預設</button>'+'")
    # 單元1多餘說明刪除（同上，只套單元1）：各區說明段與編輯框預設說明清空，
    # 但保存/錯誤訊息元素保留，訊息出現時照常顯示。其他單元維持原文。
    video_note=""; vocab_note=""; act_intro=""; task_note=""
    vocab_edit_default=""; slot_edit_default=""; slot_empty_extra=""
    order_edit_note=""; cat_edit_note=""
    html=f"""<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;700;900&family=Noto+Serif+TC:wght@600;700;900&display=swap" rel="stylesheet">
<title>第9冊第{u['n']}單元 {esc(u['title'])}｜臺灣手語互動網頁</title>{unit_bg_head('book9Unit'+str(u['n'])+'Bg')}
<style>{css}</style></head><body><div class="unit-topbar"><a href="https://tinas42527-wq.github.io/2026-12-22-festival-sign-language/portal.html" style="display:inline-flex;align-items:center;align-self:flex-start;margin:10px 14px 2px;padding:5px 11px;border:1px solid color-mix(in srgb,var(--accent,#7c5cbf) 55%,#fff);border-radius:999px;background:rgba(255,255,255,.92);color:#333876;font-family:'Noto Sans TC','PingFang TC','Microsoft JhengHei',sans-serif;font-size:13.5px;font-weight:700;line-height:1.35;text-decoration:none;box-shadow:inset 3px 0 0 var(--accent,#7c5cbf),0 3px 10px rgba(85,101,124,.10);position:relative;z-index:50">←回總入口</a>{UNIT_BG_MENU}
<header class="hero-wrap"><figure class="hero" style="margin:0"><img src="{hero_uri('hero'+str(u['n'])+'.jpg')}" alt=""></figure>
<div class="hero-card">{hero_tag}
<h1><span class="h1-unit">{UNIT_CN[u['n']]}</span>{esc(u['title'])}</h1><p class="sub">{UNIT_SUB[u['n']]}</p>
<div class="hero-meta"><span id="lessonCount">課文 {len(u['lesson'])} 句</span><span>詞彙 {len(u['vocab'])} 個</span><span>教育部影片</span><span>語序練習 20 題</span><span>句型：{UNIT_PAT[u['n']]}</span></div></div></header>
<nav><a class="home" href="index.html">← 回本冊入口</a><a href="#video">課文影片</a><a href="#lesson">課文</a><a href="#vocab">手語詞彙</a><a href="#act">綜合活動</a><a href="#order">語序練習</a><a href="#task">任務卡</a></nav>
<main>
<section id="video"><div class="sec-head"><h2>課文影片</h2>{video_en}</div>{video_desc}
<div class="vwrap" id="vwrap"><div class="vph">{vph_inner}</div></div>
{vid_btns}
<div id="vpanel"></div>{video_note}</section>
{lesson_head}
{lesson_desc}
<div id="lessonBox"></div></section>
{vocab_head}
{vocab_note}
<div id="vocabEdit" style="display:none"></div>
<div class="grid" id="vocabGrid"></div></section>
<section id="act"><div class="sec-head"><h2>綜合活動</h2>{act_en}</div>{act_intro}<button type="button" class="primary actpop-start" onclick="openActPopStart(event)">▶ 彈窗上課</button><div class="chips patbtns" id="patternBtns"></div><div id="patterns"></div>
<div class="chips" id="slotBtns"></div><div id="slotBox"></div></section>
<section id="order"><div class="task-head"><div class="sec-head"><h2>手語語序練習</h2></div>
<div class="ordmeta"><span id="qTitle"></span><span class="score" id="score"></span></div>
<div class="task-btns"><button id="orderEditBtn" class="edit-switch" role="switch" aria-checked="false" aria-label="編輯本題答案開關，目前未編輯" onclick="toggleOrderEdit()"><span class="es-lab">編輯答案</span><span class="es-track" aria-hidden="true"><span class="es-knob"></span></span><span class="es-state">關</span></button>
<button onclick="resetOrderQ()">還原預設</button></div></div>
{order_desc}
<div id="qZh" style="font-size:20px;font-weight:700"></div>
<div class="ansbox" id="ansBox"></div><div id="tokBox"></div>
<div id="orderEdit" style="display:none"></div>
<div><button class="primary" onclick="checkOrder()">檢查答案</button>
<button onclick="resetOrder()">重來</button><button onclick="showAns()">看答案</button>
<button onclick="moveQ(-1)">上一題</button><button onclick="moveQ(1)">下一題</button></div>
<div id="orderMsg" style="margin-top:8px;font-weight:700"></div></section>
<section id="task"><div class="task-head"><div class="sec-head"><h2>〈{esc(u['task_title'])}〉任務卡</h2></div>
<div class="task-btns"><button class="primary" onclick="randomCats()">隨機換一組</button>
<button onclick="resetScript()">還原預設劇本</button>
<button id="editBtn" class="edit-switch" role="switch" aria-checked="false" aria-label="編輯劇本開關，目前未編輯" onclick="toggleEdit()"><span class="es-lab">編輯劇本</span><span class="es-track" aria-hidden="true"><span class="es-knob"></span></span><span class="es-state">關</span></button>
<button id="catEditBtn" class="edit-switch" role="switch" aria-checked="false" aria-label="編輯詞彙開關，目前未編輯" onclick="toggleCatEdit()"><span class="es-lab">編輯詞彙</span><span class="es-track" aria-hidden="true"><span class="es-knob"></span></span><span class="es-state">關</span></button>
<button onclick="resetCats()">還原預設詞彙</button><span class="small" id="catMark"></span>
<span class="small" id="saveMsg"></span></div></div>
{task_note}
<div id="cats"></div><div id="catEdit" style="display:none"></div>
<h3>對話劇本（<span id="lineCount"></span> 句）</h3><div class="rolelegend" id="roleLegend"></div><div id="scriptBox"></div></section>
</main>
<footer><p class="small">內容整理自臺灣手語第九冊《狗狗生病了》課本與教師手冊・{UNIT_CN[u['n']]}「{esc(u['title'])}」</p></footer>
<div id="lb"><img alt=""><div class="cap"></div></div>
<div id="sentPop" onclick="if(event.target===this)closeSentPop()"><div class="box">
<button class="x" onclick="closeSentPop()" aria-label="關閉">✕</button>
<div class="badge2" id="sentPopBadge"></div>
<div class="g" id="sentPopG"></div>
<div class="z" id="sentPopZ"></div>
<button class="primary sentvideo" id="sentPopVideo" onclick="playSentPopVideo()">▶ 影片</button>
<div class="popnav"><button type="button" id="sentPopPrev" onclick="navSentPop(-1)" aria-label="上一句">‹ 上一句</button><span class="popcount" id="sentPopCount"></span><button type="button" id="sentPopNext" onclick="navSentPop(1)" aria-label="下一句">下一句 ›</button></div>
</div></div>
<div id="vidPop" onclick="if(event.target===this)closeVidPop()"><div class="box">
<button class="x" onclick="closeVidPop()" aria-label="關閉影片">✕</button>
<div class="badge2" id="vidPopBadge"></div>
<div class="vwrap" id="vidWrap"><div class="vph">載入中…</div></div>
<p class="small" id="vidPopStatus"></p>
<div class="g" id="vidPopG"></div>
<div class="z" id="vidPopZ"></div>
<div class="vidtools"><button class="primary" id="vidPopReplay" onclick="replayVidPop()">↻ 重播</button></div>
<div class="popnav" id="vidPopNav"><button type="button" id="vidPopPrev" onclick="navVidPop(-1)" aria-label="上一句">‹ 上一句</button><span class="popcount" id="vidPopCount"></span><button type="button" id="vidPopNext" onclick="navVidPop(1)" aria-label="下一句">下一句 ›</button></div>
</div></div>
<div id="pop" onclick="if(event.target===this)closePop()"><div class="box">
<button class="x" onclick="closePop()" aria-label="關閉">✕</button>
<div class="badge2" id="popbadge"></div><div class="word" id="popword"></div>
<div id="popbody"><div class="noimg">載入中…</div></div>
<div class="ex"><div class="exhead"><div class="lab">例句<span class="small" id="popExMark"></span></div>{pop_ex_head}</div><div class="g" id="popExG"></div><div class="z" id="popExZ"></div><div class="exedit" id="popExEdit" style="{pop_exedit_style}"></div><p class="small exmsg" id="popExMsg"></p></div>
<div class="popnav"><button type="button" onclick="navPop(-1)" aria-label="上一個詞彙">‹ 上一個</button><span class="popcount" id="popCount"></span><button type="button" onclick="navPop(1)" aria-label="下一個詞彙">下一個 ›</button></div>
</div></div>
<script>
const U={json.dumps(data,ensure_ascii=False)};
const START=U.start;
{JS_COMMON.replace("__FB__",FB).replace("__BOOK__","9")}{unit_js}
/* video */
let vTimer=null,vLoadCb=null;
function videoLoaded(){{if(vLoadCb){{const f=vLoadCb;vLoadCb=null;f();}}}}
function playVideo(t,cb,wrap){{clearTimeout(vTimer);vLoadCb=cb||null;
 $(wrap||"#vwrap").innerHTML='<iframe allow="autoplay; fullscreen" allowfullscreen onload="videoLoaded()" src="https://drive.google.com/file/d/'+U.video+'/preview?autoplay=1#t='+t+'"></iframe>';}}
function stopVideo(){{clearTimeout(vTimer);vLoadCb=null;
 $("#vwrap").innerHTML='<div class="vph">{vph_inner}</div>';}}
/* 影片彈窗：逐句/課文段/從頭都在彈窗播（Drive 3 倍縮放沿用 .vwrap），
   下方顯示該句語序+中文，上一句/下一句重新載入該句時間，播完自動停可重播；
   從句子彈窗進來時句子彈窗留在下層，關閉影片回到該句（切句同步）；詞彙彈窗 z-index 更高在上層 */
let vidMode="sentence",vidIdx=-1,vidFromSent=false;
function vidPopOpen(){{const p=$("#vidPop");return !!(p&&p.style.display==="grid");}}
function vidMax(){{return Math.min(U.times.length,lessonList.length);}}
function vidStatus(t){{const s=$("#vidPopStatus");if(s)s.textContent=t;}}
function renderVidPopText(){{const nav=$("#vidPopNav"),g=$("#vidPopG"),z=$("#vidPopZ");
 if(vidMode==="sentence"){{const s=lessonList[vidIdx]||{{g:"",z:""}};
  $("#vidPopBadge").textContent="課文第 "+(vidIdx+1)+" 句・影片";
  g.innerHTML=glossHtml(s.g);g.style.display="";
  const hide=(typeof zhHidden!=="undefined"&&zhHidden);
  z.textContent=s.z||"";z.style.display=(!s.z||hide)?"none":"block";
  $("#vidPopCount").textContent="第 "+(vidIdx+1)+" / 共 "+lessonList.length+" 句";
  $("#vidPopPrev").disabled=vidIdx<=0;
  $("#vidPopNext").disabled=vidIdx>=vidMax()-1;
  nav.style.display="flex";}}
 else{{$("#vidPopBadge").textContent=vidMode==="lesson"?"課文影片":"從頭播放（含詞彙教學）";
  g.innerHTML="";g.style.display="none";
  z.textContent=vidMode==="lesson"?"從課文段開始，跳過前面的詞彙教學":"從最前面播，包含詞彙教學";
  z.style.display="block";nav.style.display="none";}}}}
function refreshVidPopText(){{if(vidPopOpen())renderVidPopText();}}
function showVidPop(){{renderVidPopText();$("#vidPop").style.display="grid";
 const bx=$("#vidPop .box");if(bx)bx.scrollTop=0;}}
function loadVidPop(t){{vidStatus("載入中…載入後請按播放鍵（Drive 預覽不會自動播放）");
 playVideo(t,()=>vidStatus("播放中…請按播放鍵"),"#vidWrap");}}
function openVidPop(mode){{vidMode=mode;vidFromSent=false;showVidPop();
 loadVidPop(mode==="lesson"?START:0);}}
function loadVidSentence(){{const i=vidIdx;renderVidPopText();
 const end=(i+1<U.times.length?U.times[i+1]:U.times[i]+6)+1.5;
 vidStatus("第"+(i+1)+"句載入中…載入後請按播放鍵");
 /* 計時從播放器載入完成才開始，不能從點按鈕就計時：
    Drive 預覽不會自動播放，載入＋按播放常超過一句長度，提早計時會在句子播完前就停掉 */
 playVideo(U.times[i],()=>{{
  vidStatus("第"+(i+1)+"句播放中…請按播放鍵");
  clearTimeout(vTimer);vTimer=setTimeout(()=>{{
   if(!vidPopOpen()||vidMode!=="sentence"||vidIdx!==i)return;
   clearTimeout(vTimer);vLoadCb=null;
   $("#vidWrap").innerHTML='<div class="vph">第'+(i+1)+'句播完了<br>點「重播」再看一次，或按下一句</div>';
   vidStatus("第"+(i+1)+"句播完了");}},(end-U.times[i])*1000);}}, "#vidWrap");}}
function playSentence(i,fromSent){{if(i>=U.times.length)return;
 vidMode="sentence";vidIdx=i;vidFromSent=!!fromSent;showVidPop();loadVidSentence();}}
function replayVidPop(){{if(vidMode==="sentence")loadVidSentence();
 else loadVidPop(vidMode==="lesson"?START:0);}}
function navVidPop(d){{if(!vidPopOpen()||vidMode!=="sentence")return;
 const i=vidIdx+d;if(i<0||i>=vidMax())return;vidIdx=i;
 if(vidFromSent&&sentPopIdx>=0){{sentPopIdx=i;renderSentPop();}}
 loadVidSentence();}}
function closeVidPop(){{clearTimeout(vTimer);vLoadCb=null;
 const p=$("#vidPop");if(p)p.style.display="none";
 const w=$("#vidWrap");if(w)w.innerHTML='<div class="vph">影片已關閉</div>';
 if(vidFromSent&&sentPopIdx>=0)renderSentPop();
 vidFromSent=false;}}
document.addEventListener("keydown",e=>{{if(!vidPopOpen())return;
 const vp=$("#pop");if(vp&&vp.style.display==="grid")return;
 const t=e.target;if(t&&(t.tagName==="INPUT"||t.tagName==="TEXTAREA"||t.isContentEditable))return;
 if(e.key==="Escape"){{closeVidPop();e.stopImmediatePropagation();}}
 else if(e.key==="ArrowLeft"){{navVidPop(-1);e.stopImmediatePropagation();}}
 else if(e.key==="ArrowRight"){{navVidPop(1);e.stopImmediatePropagation();}}}});
(function(){{let tx=null,ty=null;const p=$("#vidPop");if(!p)return;
 p.addEventListener("touchstart",e=>{{const t=e.changedTouches[0];tx=t.clientX;ty=t.clientY;}},{{passive:true}});
 p.addEventListener("touchend",e=>{{if(tx===null)return;const t=e.changedTouches[0];
  const dx=t.clientX-tx,dy=t.clientY-ty;tx=ty=null;
  if(Math.abs(dx)>56&&Math.abs(dx)>Math.abs(dy)*1.6)navVidPop(dx<0?1:-1);}},{{passive:true}});}})();
/* lesson */
/* 手語詞彙顯示以／隔開（只改顯示，不改儲存資料）；多空格=停頓，保留額外空格 */
function glossSep(s){{return String(s==null?"":s)
 .replace(/( *)([／\/])( *)/g,(m,a,sl,b)=>"／"+" ".repeat(a&&b?a.length+b.length-2:Math.max(0,a.length+b.length-1)))
 .replace(/(\S)( +)(?=\S)/g,(m,a,sp)=>a==="／"?m:a+"／"+" ".repeat(sp.length-1));}}
function glossHtml(g){{const parts=String(g||"").trim().split(/(\\s+|[／\\/]+)/);return parts.map((t,i)=>{{if(!t||i===0&&/^[\\s／\\/]+$/.test(t)||i===parts.length-1&&/^[\\s／\\/]+$/.test(t))return "";if(/^[\\s／\\/]+$/.test(t)){{const n=t.replace(/[／\\/]/g,"").length;return n>1?'<span class="pause" aria-hidden="true" style="width:'+((n-1)*0.55)+'em"></span>':"";}}const w=t.replace(/[，。！？、：；「」『』…]/g,"");return '<span class="tok" data-w="'+lEsc(w)+'" title="點看圖片和例句">'+lEsc(t)+'</span>';}}).join("");}}
{unit1_lesson_js}{lesson_js}
document.addEventListener("click",e=>{{const t=e.target.closest(".tok");if(t&&t.dataset.w)showVocab(t.dataset.w);}});
document.addEventListener("keydown",e=>{{if(e.key==="Escape")closePop();}});
let zhHidden=false;
function toggleZh(){{zhHidden=!zhHidden;$("#lessonBox").classList.toggle("hidezh",zhHidden);
 $("#hideBtn").textContent=zhHidden?"顯示中文翻譯":"隱藏中文翻譯";}}
/* 詞彙清單可編輯：雲端保存 book9unitNVocab（整包 vocab+ts，還原寫 tombstone，
   ts 較新者勝；?room= 分流同課文/劇本）。舊版只存本機的裸陣列自動遷移上傳；
   有 room 時只讀本教室分流鍵，絕不讀共用版無後綴舊鍵（避免共用編輯滲入教室）。
   圖片仍依詞名從共用雲端對應，不分流。 */
const VOCAB_CLOUD="/book9unit"+U.n+"Vocab"+ROOM_SUFFIX+".json";
const VLS="book9u"+U.n+"-vocab"+ROOM_SUFFIX;
let vocabList=[...U.vocab],vocabTs=0,vocabDeleted=false,vocabDirty=false,vocabCloudTs=0,vocabSaveTimer=null,vocabMsg="";
function normVocab(a){{if(!Array.isArray(a))return null;
 const cl=a.filter(w=>typeof w==="string"&&w.trim()).map(w=>w.trim());
 return cl.length?cl:null;}}
function readVocabLocal(key){{try{{const sv=JSON.parse(localStorage.getItem(key)||"null");
  if(Array.isArray(sv)){{const cl=normVocab(sv);return cl?{{vocab:cl,ts:1}}:null;}} /* 舊版裸陣列無 ts：視為最舊本機編輯，雲端為空時遷移上傳 */
  if(sv&&typeof sv==="object"){{if(sv.deleted)return {{deleted:true,ts:sv.ts||0}};
   const cl=normVocab(sv.vocab);if(cl)return {{vocab:cl,ts:sv.ts||0}};}}
 }}catch(_ ){{}}return null;}}
(function(){{let sv=readVocabLocal(VLS);
 if(sv){{vocabTs=sv.ts||0;vocabDeleted=!!sv.deleted;
  if(!vocabDeleted&&sv.vocab)vocabList=sv.vocab;}}}})();
let vocabEditing=false,editVocab=[];
function vocabPayload(){{return vocabDeleted?{{deleted:true,ts:vocabTs}}:{{vocab:[...vocabList],ts:vocabTs}};}}
function persistVocab(){{try{{localStorage.setItem(VLS,JSON.stringify(vocabPayload()));}}catch(_ ){{}}}}
function setVocabMsg(t){{vocabMsg=t;const el=$("#vocabEditMsg");if(el)el.textContent=t;
 const h=$("#vocabMsg");if(h)h.textContent=t;}}
async function syncVocab(note){{try{{const d=await roomCloudData(FB+VOCAB_CLOUD);const cts=(d&&d.ts)||0;vocabCloudTs=Math.max(vocabCloudTs,cts);
  const cloudList=d&&!d.deleted?normVocab(d.vocab):null;
  if(d&&(d.deleted||cloudList)&&!vocabDirty&&cts>=vocabTs){{
   /* 雲端較新（含還原 tombstone）：套用，不讓舊本機資料復活；編輯中的草稿不覆蓋 */
   vocabTs=cts;vocabDeleted=!!d.deleted;vocabList=vocabDeleted?[...U.vocab]:cloudList;
   persistVocab();renderVocab();
   if(vocabEditing)setVocabMsg("已載入雲端詞彙 ✓（編輯中的清單沒有被覆蓋，儲存後以你的清單為準）");
   else if(note)setVocabMsg(note+"・✓ 已保存");
   return;}}
  if(vocabTs>0){{
   if(vocabDirty&&cts>=vocabTs){{vocabTs=cts+1;persistVocab();}} /* 本次編輯為準，ts 推到雲端之上避免被舊資料蓋回 */
   persistVocab(); /* 舊格式：把升級後格式寫回本機（分流）鍵 */
   if(vocabTs>cts||vocabDirty)await fbPut(VOCAB_CLOUD,vocabPayload());}}
  vocabDirty=false;
  if(note)setVocabMsg(note+"・✓ 已保存");
 }}catch(e){{if(note)setVocabMsg(note+"・已保存（本機，雲端失敗，連上網路後再改一次就會同步）");}}}}
async function loadVocabCloud(){{await syncVocab("");}}
function saveVocabCloud(note){{vocabDirty=true;
 vocabTs=Math.max(Date.now(),vocabTs+1,vocabCloudTs+1);persistVocab();
 setVocabMsg(note+"・保存到雲端中…");
 clearTimeout(vocabSaveTimer);vocabSaveTimer=setTimeout(()=>syncVocab(note),600);}}
function vEsc(s){{return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");}}
function vocabIsEdited(){{return vocabList.join("\u0001")!==U.vocab.join("\u0001");}}
const io=new IntersectionObserver(es=>{{es.forEach(async e=>{{if(!e.isIntersecting)return;io.unobserve(e.target);
 const w=e.target.dataset.w;try{{const src=await vocabImg(w);
  if(src){{e.target.querySelector(".noimg").outerHTML='<img alt="'+vEsc(w)+'" src="'+src+'">';e.target.dataset.src=src;}}
  else e.target.querySelector(".noimg").textContent="尚無圖片";
 }}catch(_ ){{const n=e.target.querySelector(".noimg");if(n)n.textContent="載入失敗";}}}});}},{{rootMargin:"200px"}});
function renderVocab(){{io.disconnect();
 $("#vocabGrid").innerHTML=vocabList.map(w=>'<div class="card" data-w="'+vEsc(w)+'"><div class="noimg">載入中…</div><div class="w">'+vEsc(w)+'</div></div>').join("");
 $$("#vocabGrid .card").forEach(c=>{{c.onclick=()=>showVocab(c.dataset.w,c.dataset.src);io.observe(c);}});
 $("#vocabMark").textContent=(vocabEditing&&vocabIsEdited())?"（已修改）":"";}}
function toggleVocabEdit(){{
 if(vocabEditing){{if(!saveVocab(true))return; /* 完成編輯即儲存，驗證不過留在編輯 */
  vocabEditing=false;setEditSwitch($("#vocabEditBtn"),"編輯詞彙",false);$("#vocabMark").textContent="";
  $("#vocabEdit").style.display="none";return;}}
 vocabEditing=true;setEditSwitch($("#vocabEditBtn"),"編輯詞彙",true);$("#vocabMark").textContent=vocabIsEdited()?"（已修改）":"";
 $("#vocabEdit").style.display="block";editVocab=[...vocabList];renderVocabEdit();}}
function renderVocabEdit(msg){{$("#vocabEdit").innerHTML='<div class="ordedit"><b style="color:var(--dark)">編輯本單元詞彙</b>'
 +'<label>詞彙（可改名、← → 移動順序、✕ 刪除）</label><div class="vocrows">'
 +editVocab.map((w,k)=>'<span class="vocrow"><button onclick="moveVocab('+k+',-1)" title="往前移">←</button>'
   +'<input type="text" value="'+vEsc(w)+'" oninput="vocabText('+k+',this.value)" onchange="vocabText('+k+',this.value)">'
   +'<button onclick="moveVocab('+k+',1)" title="往後移">→</button>'
   +'<button onclick="delVocab('+k+')" title="刪除這個詞">✕</button></span>').join("")
 +'</div><div class="ordadd"><input type="text" id="vocabNew" placeholder="新增詞彙（可一次輸入多個，用空白分開）">'
 +'<button onclick="addVocab()">＋新增詞彙</button></div>'
 +'<div><button class="primary" onclick="saveVocab()">儲存詞彙</button>'
 +'<button onclick="resetVocab()">還原預設</button></div></div>'
 +'<p class="small" id="vocabEditMsg">'+(msg||vocabMsg||"{vocab_edit_default}")+'</p></div>';}}
function syncEditVocab(){{$$("#vocabEdit .vocrow input").forEach((inp,k)=>{{editVocab[k]=inp.value.trim();}});}}
function vocabText(k,v){{editVocab[k]=v.trim();}}
function moveVocab(k,d){{syncEditVocab();const j=k+d;if(j<0||j>=editVocab.length)return;
 [editVocab[k],editVocab[j]]=[editVocab[j],editVocab[k]];renderVocabEdit();}}
function delVocab(k){{syncEditVocab();editVocab.splice(k,1);renderVocabEdit();}}
function addVocab(){{syncEditVocab();const v=$("#vocabNew").value.trim();if(!v)return;
 editVocab.push(...v.split(/\s+/).filter(Boolean));renderVocabEdit();}}
function saveVocab(fromFinish){{syncEditVocab();
 const seen=new Set(),cl=[];
 editVocab.map(w=>w.trim()).filter(Boolean).forEach(w=>{{if(!seen.has(w)){{seen.add(w);cl.push(w);}}}});
 if(!cl.length){{renderVocabEdit("詞彙不能全部刪掉，至少留一個喔");return false;}}
 vocabList=cl;editVocab=[...cl];vocabDeleted=!vocabIsEdited();
 renderVocab();if(!fromFinish)renderVocabEdit("詞彙・保存到雲端中…");
 saveVocabCloud("詞彙");return true;}}
function resetVocab(){{if(!confirmRestore("詞彙"))return false;vocabList=[...U.vocab];editVocab=[...U.vocab];vocabDeleted=true;
 renderVocab();if(vocabEditing)renderVocabEdit("已還原預設詞彙・保存到雲端中…");
 saveVocabCloud("已還原預設詞彙");}}
renderVocab();loadVocabCloud();
function closePop(){{popSeq++;exEditing=false;$("#pop").style.display="none";}}
function defaultExampleOf(w){{if(U.examples[w])return U.examples[w];
 const s=lessonList.find(s=>s.g.split(/\s+/).some(t=>t.replace(/[，。！？、：；「」『』…]/g,"")===w))||lessonList.find(s=>s.g.includes(w));
 return s?[s.g,s.z]:["我 "+w+"。","我"+w+"。"];}}
/* 例句可編輯：每單元一個雲端物件 book9unitNExamples，逐詞 g/z/ts；
   還原預設寫 tombstone，避免其他裝置舊本機資料把已還原例句推回來。
   保存前先讀雲端逐詞合併（ts 較新者勝），兩位老師改不同詞不會互蓋。 */
const EX_CLOUD="/book9unit"+U.n+"Examples"+ROOM_SUFFIX+".json";
const EX_LS="book9u"+U.n+"-examples"+ROOM_SUFFIX;
let exEdited={{}},exEditing=false,exMsg="";
try{{exEdited=JSON.parse(localStorage.getItem(EX_LS)||"{{}}")||{{}};}}catch(_ ){{exEdited={{}};}}
function exValid(e){{return e&&typeof e.g==="string"&&e.g.trim()&&!e.deleted;}}
function exampleOf(w){{const e=exEdited[w];return exValid(e)?[e.g,e.z||""]:defaultExampleOf(w);}}
function exIsEdited(w){{const e=exEdited[w];if(!exValid(e))return false;const d=defaultExampleOf(w);return e.g!==d[0]||(e.z||"")!==d[1];}}
function persistExamples(){{try{{localStorage.setItem(EX_LS,JSON.stringify(exEdited));}}catch(_ ){{}}}}
function mergeExamples(cloud){{let localNewer=false;const out={{}};
 const keys=new Set([...Object.keys(cloud||{{}}),...Object.keys(exEdited||{{}})]);
 keys.forEach(w=>{{const c=(cloud||{{}})[w],l=(exEdited||{{}})[w];
  if(l&&(!c||(l.ts||0)>(c.ts||0))){{out[w]=l;localNewer=true;}}
  else if(c)out[w]=c;}});
 return {{merged:out,localNewer}};}}
async function syncExamples(msg){{try{{const cloud=(await roomCloudData(FB+EX_CLOUD))||{{}};const m=mergeExamples(cloud);
  exEdited=m.merged;persistExamples();
  if(m.localNewer)await fbPut(EX_CLOUD,exEdited);
  exMsg=msg||"✓ 已保存";
 }}catch(e){{exMsg="已保存（本機，雲端失敗，連上網路後再改一次就會同步）";}}
 if(popWord&&!exEditing)renderExample(popWord);else{{const m=$("#popExMsg");if(m)m.textContent=exMsg;}}}}
async function loadExamplesCloud(){{try{{const cloud=(await roomCloudData(FB+EX_CLOUD))||{{}};const m=mergeExamples(cloud);
  exEdited=m.merged;persistExamples();
  if(m.localNewer){{try{{await fbPut(EX_CLOUD,exEdited);}}catch(_ ){{}}}}
  if(popWord&&!exEditing)renderExample(popWord);
 }}catch(_ ){{}}}}
function renderExample(w){{const ex=exampleOf(w);
 $("#popExG").textContent=glossSep(ex[0]);$("#popExZ").textContent=ex[1];
 $("#popExMark").textContent=(exEditing&&exIsEdited(w))?"（已修改）":"";
 $("#popExMsg").textContent=exMsg;
 setEditSwitch($("#popExEditBtn"),"編輯",exEditing,"編輯例句");
 const box=$("#popExEdit");box.style.display=exEditing?"block":"none";if(!exEditing)box.innerHTML="";
 const _pg=$("#popExGIn"),_pz=$("#popExZIn"),_keep=(_pg&&exEditing)?[_pg.value,_pz?_pz.value:""]:null;
 if(exEditing&&!_keep)box.innerHTML='<label>手語語序例句</label><input type="text" id="popExGIn" value="'+vEsc(ex[0])+'">'
  +'<label>中文翻譯（可留空）</label><input type="text" id="popExZIn" value="'+vEsc(ex[1])+'">'
  +'<div style="margin-top:10px"><button class="primary" onclick="saveExample()">儲存例句</button>'
  +'<button onclick="resetExample()">還原預設</button></div>';}}
function toggleExampleEdit(){{
 if(exEditing){{const gEl=$("#popExGIn");
  if(gEl&&gEl.value.trim()){{saveExample(true);return;}} /* 完成編輯即儲存並關閉 */
  if(gEl){{exMsg="手語語序例句不能空白喔";const m=$("#popExMsg");if(m)m.textContent=exMsg;return;}}}}
 exEditing=!exEditing;exMsg="";if(popWord)renderExample(popWord);
 if(exEditing){{const bx=$("#popExEdit"),gi=$("#popExGIn");
  if(bx)bx.scrollIntoView({{behavior:"smooth",block:"center"}});
  if(gi)setTimeout(()=>{{gi.focus();gi.setSelectionRange(gi.value.length,gi.value.length);}},80);}}}}
async function saveExample(closeAfter){{if(!popWord)return;const w=popWord;
 const g=$("#popExGIn").value.trim(),z=$("#popExZIn").value.trim();
 if(!g){{exMsg="手語語序例句不能空白喔";const m=$("#popExMsg");if(m)m.textContent=exMsg;return;}}
 if(closeAfter)exEditing=false;
 const d=defaultExampleOf(w);
 const ts=Math.max(Date.now(),((exEdited[w]||{{}}).ts||0)+1);
 exEdited[w]=(g===d[0]&&z===d[1])?{{deleted:true,ts:ts}}:{{g:g,z:z,ts:ts}};
 persistExamples();exMsg="保存到雲端中…";renderExample(w);
 await syncExamples("✓ 已保存");}}
async function resetExample(){{if(!popWord)return false;if(!confirmRestore("例句（「"+popWord+"」）"))return false;const w=popWord;
 exEditing=false;exEdited[w]={{deleted:true,ts:Math.max(Date.now(),((exEdited[w]||{{}}).ts||0)+1)}};persistExamples();
 exMsg="保存到雲端中…";renderExample(w);
 await syncExamples("已還原預設例句（雲端）✓");}}
loadExamplesCloud();
let popWord="",popIdx=-1,popSeq=0;
function popTools(w){{popWord=w;return '<div class="imgtools"><label class="imgbtn">更換圖片<input type="file" accept="image/*" hidden onchange="uploadVocabImg(this)"></label><button type="button" onclick="openLibPickerVocab()">從雲端圖庫選</button>{pop_tools_extra}<span class="small" id="popImgMsg"></span></div>';}}
async function uploadVocabImg(inp){{const f=inp.files[0];inp.value="";if(!f||!popWord)return;
 const w=popWord,msg=$("#popImgMsg");if(msg)msg.textContent="上傳中…";
 try{{const data=await compressImg(f,1000);const raw=await libFetchIndex();
  const curId=_idx[w]||_idx[ALIAS[w]||""];
  const cur=curId?raw[curId]:null;
  const others=cur?(cur.names||[]).filter(n=>n!==w):[];
  if(!curId){{const id="im"+Date.now().toString(36)+Math.random().toString(36).slice(2,8);
   await libPut("/images/"+id+".json",{{data:data}});
   await libPut("/imagesIndex/"+id+".json",{{id:id,names:[w],src:w+".jpg",legacy:false,book:LIB_BOOK,unit:U.n,source:"vocab-upload",size:data.length,updatedAt:Date.now(),library:true}});
   if(_idx)_idx[w]=id;libCache[id]=data;}}
  else if(others.length){{/* copy-on-write：目前圖被其他詞彙共用，不可覆寫大檔影響其他詞；
   另建新 id 存新圖（names 只含本詞），舊圖 names 移除本詞，其他詞維持原圖 */
   const id="im"+Date.now().toString(36)+Math.random().toString(36).slice(2,8);
   await libPut("/images/"+id+".json",{{data:data}});
   await libPut("/imagesIndex/"+id+".json",{{id:id,names:[w],src:w+".jpg",legacy:false,book:LIB_BOOK,unit:U.n,source:"vocab-upload",size:data.length,updatedAt:Date.now(),library:true}});
   if((cur.names||[]).includes(w)){{const ne=Object.assign({{}},cur);ne.id=curId;ne.names=cur.names.filter(n=>n!==w);ne.updatedAt=Date.now();
    await libPut("/imagesIndex/"+curId+".json",ne);}}
   if(_idx)_idx[w]=id;libCache[id]=data;}}
  else{{await libPut("/images/"+curId+".json",{{data:data}});libCache[curId]=data;}}
  $("#popbody").innerHTML='<img src="'+data+'" alt="'+w+'">'+popTools(w);
  const m2=$("#popImgMsg");if(m2)m2.textContent="已存到雲端 ✓";
  renderVocab();
 }}catch(e){{const m2=$("#popImgMsg");if(m2)m2.textContent="失敗："+e.message+"，請再試一次";}}}}
async function showVocab(w,src){{const seq=++popSeq;
 $("#popbadge").textContent="第9冊第"+U.n+"單元";
 $("#popword").textContent=w;popWord=w;popIdx=vocabList.indexOf(w);exEditing=false;exMsg="";renderExample(w);
 const pc=$("#popCount");if(pc)pc.textContent=popIdx>=0?("第 "+(popIdx+1)+" / "+vocabList.length+" 個"):"";
 $("#popbody").innerHTML=(src?'<img src="'+src+'" alt="'+vEsc(w)+'">':'<div class="noimg">載入中…</div>')+popTools(w);
 $("#pop").style.display="grid";const bx=$("#pop .box");if(bx)bx.scrollTop=0;
 if(!src){{try{{src=await vocabImg(w);}}catch(_ ){{src=null;}}
  if(seq!==popSeq||popWord!==w)return;
  $("#popbody").innerHTML=(src?'<img src="'+src+'" alt="'+vEsc(w)+'">':'<div class="noimg">尚無圖片</div>')+popTools(w);}}}}
function navPop(d){{if(!vocabList.length)return;
 if(exEditing){{const gi=$("#popExGIn");if(gi&&gi.value.trim())saveExample(true);else exEditing=false;}}
 const cur=vocabList.indexOf(popWord);
 const i=cur<0?(d>0?0:vocabList.length-1):(cur+d+vocabList.length)%vocabList.length;
 const card=$$("#vocabGrid .card")[i];
 showVocab(vocabList[i],card?card.dataset.src:undefined);}}
document.addEventListener("keydown",e=>{{if($("#pop").style.display!=="grid")return;
 const t=e.target;if(t&&(t.tagName==="INPUT"||t.tagName==="TEXTAREA"||t.isContentEditable))return;
 if(e.key==="ArrowLeft")navPop(-1);else if(e.key==="ArrowRight")navPop(1);}});
(function(){{let tx=null,ty=null;const pop=$("#pop");if(!pop)return;
 pop.addEventListener("touchstart",e=>{{const t=e.changedTouches[0];tx=t.clientX;ty=t.clientY;}},{{passive:true}});
 pop.addEventListener("touchend",e=>{{if(tx===null||exEditing)return;const t=e.changedTouches[0];
  const dx=t.clientX-tx,dy=t.clientY-ty;tx=ty=null;
  if(Math.abs(dx)>56&&Math.abs(dx)>Math.abs(dy)*1.6)navPop(dx<0?1:-1);}},{{passive:true}});}})();
{pattern_js}
let slotImgs={{}};
async function loadSlotImgs(){{try{{slotImgs=(await roomCloudData(FB+"/book9unit"+U.n+"Images"+ROOM_SUFFIX+".json"))||{{}};
 if(slotImgs["dialogue-practice"]&&!slotImgs["dialogue-1"])slotImgs["dialogue-1"]=slotImgs["dialogue-practice"];
 renderSlot(curSlot,true);}}catch(_ ){{}}}}
let curSlot=0,curQ=0;const slotKeys=["dialogue-1","dialogue-2","story"];
/* 每段可多張圖：雲端存陣列，相容舊版單張字串/物件 */
function slotImgList(key){{const v=slotImgs[key];if(Array.isArray(v))return v.filter(x=>typeof x==="string"&&x);
 if(v&&typeof v==="object")return Object.keys(v).sort((a,b)=>a-b).map(k=>v[k]).filter(x=>typeof x==="string"&&x);
 return v?[v]:[];}}
/* 每題圖片：鍵 dialogue-1-q1/story-q2 等；有本題圖用本題，沒有用本段共用圖 */
function slotQImgKey(i,j){{return slotKeys[i]+"-q"+(j+1);}}
function slotQImgList(i,j){{return slotImgList(slotQImgKey(i,j));}}
function slotEffImgList(i,j){{const q=slotQImgList(i,j);return q.length?q:slotImgList(slotKeys[i]);}}
async function saveSlotImgList(key,list){{await fbPut("/book"+LIB_BOOK+"unit"+U.n+"Images"+ROOM_SUFFIX+"/"+key+".json",list);slotImgs[key]=list;}}
async function deleteSlotImg(k){{const key=slotKeys[curSlot],list=slotImgList(key);
 if(k<0||k>=list.length)return;if(!confirm("刪除這一段的第 "+(k+1)+" 張圖片嗎？"))return;
 list.splice(k,1);try{{await saveSlotImgList(key,list);renderSlot(curSlot,true);
  const m=$("#slotImgMsg");if(m)m.textContent="已刪除，剩 "+list.length+" 張 ✓";}}
 catch(e){{const m=$("#slotImgMsg");if(m)m.textContent="刪除失敗："+e.message;}}}}
function slotGalHtml(i){{const list=slotImgList(slotKeys[i]),s=U.slots[i];
 if(!list.length)return '<div class="empty" onclick="openSlotPop(event)" style="cursor:pointer">尚未上傳'+s[0]+'圖片{slot_empty_extra}</div>';
 return '<div class="slotgal" style="display:flex;gap:8px;flex-wrap:wrap">'
  +list.map((src,k)=>'<figure style="flex:1 1 '+(list.length>2?'30%':'140px')+';margin:0;position:relative;min-width:0">'
   +'<img class="slotimg" src="'+src+'" alt="'+s[0]+'第'+(k+1)+'張" title="點一下放大練習" onclick="openSlotPop(event)">'
   +(list.length>1?'<figcaption style="text-align:center;font-size:13px;color:var(--dark)">圖 '+(k+1)+' / '+list.length+'</figcaption>':"")
   +'<button type="button" aria-label="刪除第'+(k+1)+'張" title="刪除這張" onclick="deleteSlotImg('+k+')" style="position:absolute;top:6px;right:6px;width:28px;height:28px;border-radius:50%;border:1px solid #d8c9e8;background:rgba(255,255,255,.92);cursor:pointer">✕</button></figure>').join("")
  +'</div>';}}
/* 綜合活動練習題可編輯：雲端保存 book9unitNSlots，逐題 qg/qz/ag/az/ts，
   還原寫 tombstone，保存前逐題合併 ts 較新者勝（比照例句/句型；?room= 分流）。
   舊版只存本機、無 ts 的題目視為最舊本機編輯，雲端為空時遷移上傳；
   有 room 時只讀本教室分流鍵，絕不讀共用版無後綴舊鍵（避免共用編輯滲入教室）。 */
const SLOT_CLOUD="/book9unit"+U.n+"Slots"+ROOM_SUFFIX+".json";
const SLS="book9u"+U.n+"-slots"+ROOM_SUFFIX;
let slotEdited={{}},slotEditing=false,slotEditMsg="",slotDirty={{}},slotCloudTs=0,slotSaveTimer=null;
function normSlotEdited(o){{const out={{}};if(!o||typeof o!=="object")return out;
 Object.keys(o).forEach(k=>{{const e=o[k];if(!e||typeof e!=="object")return;
  if(e.deleted)out[k]={{deleted:true,ts:e.ts||1}};
  else if(typeof e.qg==="string"&&e.qg.trim()&&typeof e.ag==="string"&&e.ag.trim())
   out[k]={{qg:e.qg,qz:e.qz||"",ag:e.ag,az:e.az||"",ts:e.ts||1}};}});
 return out;}}
function readSlotLocal(key){{try{{const raw=localStorage.getItem(key);
  if(raw===null)return null;return normSlotEdited(JSON.parse(raw)||{{}});}}catch(_ ){{return null;}}}}
(function(){{let sv=readSlotLocal(SLS);
 slotEdited=sv||{{}};}})();
function slotEsc(x){{return String(x).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");}}
function splitQA(t){{const p=String(t||"").split("／");return {{g:(p[0]||"").trim(),z:p.slice(1).join("／").trim()}};}}
function slotDefaultQA(i,j){{const d=U.slots[i][2][j],q=splitQA(d[0]),a=splitQA(d[1]);
 return {{qg:q.g,qz:q.z,ag:a.g,az:a.z}};}}
function slotQA(i,j){{const e=slotEdited[i+"-"+j];
 if(e&&!e.deleted&&typeof e.qg==="string"&&e.qg.trim()&&typeof e.ag==="string"&&e.ag.trim())
  return {{qg:e.qg,qz:e.qz||"",ag:e.ag,az:e.az||"",edited:true}};
 const d=slotDefaultQA(i,j);d.edited=false;return d;}}
function qaSp(x){{return slotEsc(x).replace(/ {{2,}}/g,m=>"&nbsp;".repeat(m.length-1)+" ");}}
function qaHtml(g,z){{return '<div class="g" style="white-space:pre-wrap">'+qaSp(glossSep(g))+'</div>'+(z?'<div class="z" style="white-space:pre-wrap">'+qaSp(z)+'</div>':"");}}
function saveSlotEdited(){{try{{localStorage.setItem(SLS,JSON.stringify(slotEdited));}}catch(_ ){{}}}}
function mergeSlots(cloud){{let localNewer=false;const out={{}},cloudN=normSlotEdited(cloud||{{}});
 const keys=new Set([...Object.keys(cloudN),...Object.keys(slotEdited||{{}})]);
 keys.forEach(k=>{{const c=cloudN[k],l=slotEdited[k];
  if(c)slotCloudTs=Math.max(slotCloudTs,c.ts||0);
  /* 本次開啟後老師改過的題目以本機為準，慢回來的雲端舊資料不能蓋掉 */
  if(l&&(slotDirty[k]||!c||(l.ts||0)>(c.ts||0))){{
   if(slotDirty[k]&&c&&(l.ts||0)<=(c.ts||0))l.ts=(c.ts||0)+1;
   out[k]=l;localNewer=true;}}
  else if(c)out[k]=c;}});
 return {{merged:out,localNewer:localNewer}};}}
function setSlotMsg(t){{slotEditMsg=t;const el=$("#slotEditMsg");if(el)el.textContent=t;}}
async function syncSlots(note){{try{{const cloud=(await roomCloudData(FB+SLOT_CLOUD))||{{}};const m=mergeSlots(cloud);
  slotEdited=m.merged;saveSlotEdited();
  if(m.localNewer)await fbPut(SLOT_CLOUD,slotEdited);
  slotDirty={{}};
  if(note)setSlotMsg(note+"・✓ 已保存");
 }}catch(e){{if(note)setSlotMsg(note+"・已保存（本機，雲端失敗，連上網路後再改一次就會同步）");}}
 if(!slotEditing)renderSlot(curSlot,true);}}
async function loadSlotsCloud(){{try{{const cloud=(await roomCloudData(FB+SLOT_CLOUD))||{{}};const m=mergeSlots(cloud);
  slotEdited=m.merged;saveSlotEdited();
  if(m.localNewer){{try{{await fbPut(SLOT_CLOUD,slotEdited);}}catch(_ ){{}}}}
  if(!slotEditing)renderSlot(curSlot,true);
 }}catch(_ ){{}}}}
function saveSlotsCloud(note){{setSlotMsg(note+"・保存到雲端中…");
 clearTimeout(slotSaveTimer);slotSaveTimer=setTimeout(()=>syncSlots(note),600);}}
function slotEditHtml(){{const q=slotQA(curSlot,curQ);
 return '<div class="ordedit"><b style="color:var(--dark)">編輯本題（'+U.slots[curSlot][0]+' 第 '+(curQ+1)+' 題）</b>'
 +'<label>題目手語語序</label><input type="text" id="sqg" value="'+slotEsc(q.qg)+'">'
 +'<label>題目中文翻譯（可留空）</label><input type="text" id="sqz" value="'+slotEsc(q.qz)+'">'
 +'<label>答案手語語序</label><input type="text" id="sag" value="'+slotEsc(q.ag)+'">'
 +'<label>答案中文翻譯（可留空）</label><input type="text" id="saz" value="'+slotEsc(q.az)+'">'
 +'<div style="margin-top:10px"><button class="primary" onclick="saveSlotQ()">儲存本題</button>'
 +'<button onclick="resetSlotQ()">還原預設</button></div></div>'
 +'<p class="small" id="slotEditMsg">'+slotEsc(slotEditMsg||"{slot_edit_default}")+'</p></div>';}}
function toggleSlotEdit(){{
 if(slotEditing){{if(saveSlotQ(true))return;return;}} /* 完成編輯即儲存關閉；驗證不過留在編輯 */
 slotEditing=true;slotEditMsg="";renderSlot(curSlot,true);}}
function saveSlotQ(closeAfter){{const v={{qg:$("#sqg").value.trim(),qz:$("#sqz").value.trim(),
  ag:$("#sag").value.trim(),az:$("#saz").value.trim()}};
 if(!v.qg||!v.ag){{slotEditMsg="題目和答案的手語語序都不能空白喔";
  const m=$("#slotEditMsg");if(m)m.textContent=slotEditMsg;return false;}}
 if(closeAfter)slotEditing=false;
 const d=slotDefaultQA(curSlot,curQ),k=curSlot+"-"+curQ;
 const ts=Math.max(Date.now(),((slotEdited[k]||{{}}).ts||0)+1,slotCloudTs+1);
 slotEdited[k]=(v.qg===d.qg&&v.qz===d.qz&&v.ag===d.ag&&v.az===d.az)
  ?{{deleted:true,ts:ts}}:{{qg:v.qg,qz:v.qz,ag:v.ag,az:v.az,ts:ts}};
 slotDirty[k]=true;saveSlotEdited();
 slotEditMsg="本題・保存到雲端中…";renderSlot(curSlot,true);saveSlotsCloud("本題");return true;}}
function resetSlotQ(){{if(!confirmRestore("本題（第 "+(curQ+1)+" 題）"))return false;const k=curSlot+"-"+curQ;
 slotEdited[k]={{deleted:true,ts:Math.max(Date.now(),((slotEdited[k]||{{}}).ts||0)+1,slotCloudTs+1)}};
 slotDirty[k]=true;saveSlotEdited();
 slotEditMsg="已還原預設題目・保存到雲端中…";renderSlot(curSlot,true);saveSlotsCloud("已還原預設題目");}}
$("#slotBtns").innerHTML=U.slots.map((s,i)=>'<button onclick="renderSlot('+i+')">'+s[0]+'</button>').join("");
function renderSlot(i,keepQ){{curSlot=i;if(!keepQ){{curQ=0;slotEditing=false;slotEditMsg="";}}$$("#slotBtns button").forEach((b,j)=>b.classList.toggle("sel",j===i));
 const s=U.slots[i];
 if(curQ>=s[2].length)curQ=0;const q=slotQA(i,curQ);
 $("#slotBox").innerHTML='<h3 class="slothead">'+s[0]+'</h3><p class="slotdesc">'+s[1]+'</p>'
  +'<div class="slotwrap"><div class="slotimgcol">'
  +slotGalHtml(i)
  +'<div class="imgtools"><label class="imgbtn">新增圖片（可多選）<input type="file" accept="image/*" multiple hidden onchange="uploadSlotImg(this)"></label><button type="button" onclick="openLibPickerSlot()">從雲端圖庫選</button><span class="small" id="slotImgMsg"></span>'
  +'<div class="qnav"><button onclick="slotQ(-1)"'+(curQ===0?' disabled':'')+'>← 上一題</button>'
  +s[2].map((_,j)=>'<button class="qnum'+(j===curQ?' sel':'')+'" onclick="slotQTo('+j+')">'+(j+1)+'</button>').join("")
  +'<button onclick="slotQ(1)"'+(curQ===s[2].length-1?' disabled':'')+'>下一題 →</button></div></div>'
  +'</div><div class="slotqcol"><div class="qhead"><div class="qcount">第 '+(curQ+1)+' / '+s[2].length+' 題'+((slotEditing&&q.edited)?'（已修改）':'')+'</div><div class="qtools"><button class="edit-switch" role="switch" aria-checked="'+(slotEditing?'true':'false')+'" aria-label="編輯本題開關，目前'+(slotEditing?'編輯中':'未編輯')+'" onclick="toggleSlotEdit()">'+editSwitchHtml("編輯",slotEditing)+'</button>'
  +'<button onclick="resetSlotQ()">還原預設</button></div></div>'
  +(slotEditing?slotEditHtml():'')
  +'<div class="qa'+(slotEditing?'':' slotclick')+'" onclick="openSlotPop(event)"><div class="q">'+qaHtml(q.qg,q.qz)+'</div><button onclick="toggleSlotAns(this)">看答案</button><div class="a">'+qaHtml(q.ag,q.az)+'</div></div>'
  +'</div></div>';}}
function slotQ(d){{slotQTo(curQ+d);}}
function slotQTo(j){{const n=U.slots[curSlot][2].length;curQ=Math.max(0,Math.min(n-1,j));slotEditing=false;slotEditMsg="";renderSlot(curSlot,true);}}
function toggleSlotAns(b){{const a=b.nextElementSibling,on=a.style.display==='block';a.style.display=on?'none':'block';b.textContent=on?'看答案':'隱藏答案';}}
/* 綜合活動連續彈窗：句型一例句（公式在上、例句在下）→句型二例句→對話練習一→二→看圖說故事；
   上一張/下一張可跨段，段別膠囊可跳段；練習題圖上題下、答案先隱藏；編輯模式不開 */
let slotPopEl=null,slotPopAns=false,slotPopTouchX=null,actPopIdx=0;
function actPopSteps(){{const steps=[];
 patList.forEach((p,i)=>{{const sec=PAT_CN[i]||("句型"+(i+1));
  if(!p.examples.length)steps.push({{kind:"patExample",pat:i,ex:-1,sec:"pat"+i,secLabel:sec,local:"例句 0 / 0"}});
  p.examples.forEach((e,j)=>steps.push({{kind:"patExample",pat:i,ex:j,sec:"pat"+i,secLabel:sec,
   local:"例句 "+(j+1)+" / "+p.examples.length}}));}});
 U.slots.forEach((s,i)=>s[2].forEach((q,j)=>steps.push({{kind:"slot",slot:i,q:j,sec:"slot"+i,
  secLabel:s[0],local:"第 "+(j+1)+" / "+s[2].length+" 題"}})));
 return steps;}}
function ensureSlotPop(){{if(slotPopEl)return slotPopEl;
 slotPopEl=document.createElement("div");slotPopEl.id="slotPop";
 slotPopEl.innerHTML='<div class="box" role="dialog" aria-label="綜合活動彈窗上課"><button class="x" type="button" aria-label="關閉">✕</button><span class="badge2"></span><div class="popsecs"></div><div class="actpop-card"></div><div class="slotpop-img"></div><div class="slotpop-imgtools"></div><div class="slotpop-desc"></div><div class="qa"><div class="q"></div><button type="button" class="slotpop-ansbtn">顯示答案</button><div class="a"></div></div><div class="popnav"><button type="button" class="prev">‹ 上一張</button><span class="popcount"></span><button type="button" class="next">下一張 ›</button></div></div>';
 document.body.appendChild(slotPopEl);
 const secs=patList.map((p,i)=>{{return {{sec:"pat"+i,label:PAT_CN[i]||("句型"+(i+1))}};}})
  .concat(U.slots.map((s,i)=>{{return {{sec:"slot"+i,label:s[0]}};}}));
 slotPopEl.querySelector(".popsecs").innerHTML=secs.map(s=>'<button type="button" data-sec="'+s.sec+'">'+slotEsc(s.label)+'</button>').join("");
 slotPopEl.querySelectorAll(".popsecs button").forEach(b=>b.onclick=()=>{{
  const idx=actPopSteps().findIndex(s=>s.sec===b.dataset.sec);if(idx>=0)actPopGoIdx(idx);}});
 slotPopEl.querySelector(".x").onclick=closeSlotPop;
 slotPopEl.querySelector(".prev").onclick=()=>slotPopMove(-1);
 slotPopEl.querySelector(".next").onclick=()=>slotPopMove(1);
 slotPopEl.querySelector(".slotpop-ansbtn").onclick=()=>{{slotPopAns=!slotPopAns;paintSlotPopAns();}};
 slotPopEl.addEventListener("click",e=>{{if(e.target===slotPopEl)closeSlotPop();}});
 slotPopEl.addEventListener("touchstart",e=>{{slotPopTouchX=e.changedTouches[0].clientX;}},{{passive:true}});
 slotPopEl.addEventListener("touchend",e=>{{if(slotPopTouchX===null)return;const dx=e.changedTouches[0].clientX-slotPopTouchX;slotPopTouchX=null;if(Math.abs(dx)>60)slotPopMove(dx<0?1:-1);}},{{passive:true}});
 document.addEventListener("keydown",e=>{{if(!slotPopEl.classList.contains("open"))return;
  if(e.key==="Escape")closeSlotPop();else if(e.key==="ArrowLeft")slotPopMove(-1);else if(e.key==="ArrowRight")slotPopMove(1);}});
 return slotPopEl;}}
function paintSlotPopAns(){{if(!slotPopEl)return;const a=slotPopEl.querySelector(".a"),b=slotPopEl.querySelector(".slotpop-ansbtn");
 a.style.display=slotPopAns?'block':'none';b.textContent=slotPopAns?'隱藏答案':'顯示答案';}}
function actPopGoIdx(idx){{const steps=actPopSteps();if(!steps.length)return;
 actPopIdx=Math.max(0,Math.min(steps.length-1,idx));const step=steps[actPopIdx];
 if(step.kind==="slot"){{curSlot=step.slot;curQ=step.q;slotEditing=false;slotEditMsg="";renderSlot(curSlot,true);}}
 else if(curPat!==step.pat&&!patEditing)renderPattern(step.pat);
 paintSlotPop();}}
function slotPopGo(i,j){{const idx=actPopSteps().findIndex(s=>s.kind==="slot"&&s.slot===i&&s.q===j);
 if(idx>=0)actPopGoIdx(idx);}}
function paintSlotPop(){{const steps=actPopSteps();if(!steps.length)return;
 actPopIdx=Math.max(0,Math.min(steps.length-1,actPopIdx));const step=steps[actPopIdx];
 slotPopEl.querySelector(".badge2").textContent=step.secLabel+'・'+step.local+'・全部 '+(actPopIdx+1)+' / '+steps.length;
 slotPopEl.querySelectorAll(".popsecs button").forEach(b=>{{
  const on=b.dataset.sec===step.sec;b.classList.toggle("sel",on);
  if(on)b.scrollIntoView({{block:"nearest",inline:"nearest"}});}});
 const card=slotPopEl.querySelector(".actpop-card"),imgWrap=slotPopEl.querySelector(".slotpop-img"),
  desc=slotPopEl.querySelector(".slotpop-desc"),qa=slotPopEl.querySelector(".qa");
 if(step.kind==="slot"){{const s=U.slots[step.slot],imgs=slotEffImgList(step.slot,step.q),qImgs=slotQImgList(step.slot,step.q),q=slotQA(step.slot,step.q);
  card.style.display="none";card.classList.remove("has-patimg");
  imgWrap.style.display="";qa.style.display="";
  desc.style.display=s[1]?"":"none";desc.textContent=s[1]||"";
  imgWrap.innerHTML=imgs.length?'<div style="display:flex;gap:8px;height:100%;width:100%">'+imgs.map((src,k)=>'<figure style="flex:1 1 0;min-width:0;margin:0;display:flex;flex-direction:column;position:relative"><img src="'+src+'" alt="'+s[0]+'第'+(k+1)+'張" style="position:static!important;flex:1 1 auto;min-height:0;width:100%!important;height:auto!important;object-fit:contain!important">'+(qImgs.length?'<button type="button" aria-label="刪除本題第'+(k+1)+'張" title="刪除本題這張" onclick="deleteSlotQImg('+k+')" style="position:absolute;top:6px;right:6px;width:28px;height:28px;border-radius:50%;border:1px solid #d8c9e8;background:rgba(255,255,255,.92);cursor:pointer;z-index:2">✕</button>':"")+(imgs.length>1?'<figcaption style="text-align:center;font-size:14px">圖 '+(k+1)+' / '+imgs.length+'</figcaption>':"")+'</figure>').join("")+'</div>':'<div class="noimg">尚未上傳'+s[0]+'圖片</div>';
  const tools=slotPopEl.querySelector(".slotpop-imgtools");
  tools.style.display="";tools.innerHTML='<span class="small">'+(qImgs.length?"本題圖片（"+qImgs.length+" 張）":"本段共用圖・本題還沒有自己的圖")+'</span>'
   +'<label class="imgbtn">新增本題圖片（可多選）<input type="file" accept="image/*" multiple hidden onchange="uploadSlotQImg(this)"></label>'
   +'<button type="button" onclick="openLibPickerSlotQ()">從雲端圖庫選本題</button><span class="small" id="slotQImgMsg"></span>';
  slotPopEl.querySelector(".q").innerHTML=qaHtml(q.qg,q.qz);
  slotPopEl.querySelector(".a").innerHTML=qaHtml(q.ag,q.az);
 }}else{{const p=patList[step.pat];
  card.style.display="block";imgWrap.style.display="none";slotPopEl.querySelector(".slotpop-imgtools").style.display="none";desc.style.display="none";qa.style.display="none";
  const e=p.examples[step.ex]||["尚未新增例句",""];
   card.classList.toggle("has-patimg",!!e[2]);
   card.innerHTML='<div class="actpop-kicker">'+slotEsc(step.secLabel)+'・例句 '+(step.ex+1)+' / '+p.examples.length+'</div>'
    +'<div class="actpop-formula">'+slotEsc(p.formula)+'</div>'
    +(p.title?'<div class="actpop-sub">'+slotEsc(p.title)+'</div>':"")
    +patImgHtml(e)
    +'<div class="actpop-ex">'+qaHtml(e[0],e[1])+'</div>';
   hydratePatImgs(card,true);
 }}
 slotPopAns=false;paintSlotPopAns();
 const pv=slotPopEl.querySelector(".prev"),nx=slotPopEl.querySelector(".next"),
  prevStep=steps[actPopIdx-1],nextStep=steps[actPopIdx+1];
 pv.disabled=!prevStep;pv.textContent=(prevStep&&prevStep.sec!==step.sec)?'‹ '+prevStep.secLabel:'‹ 上一張';
 nx.disabled=!nextStep;nx.textContent=(nextStep&&nextStep.sec!==step.sec)?nextStep.secLabel+' ›':'下一張 ›';
 slotPopEl.querySelector(".popcount").textContent=(actPopIdx+1)+' / '+steps.length;
 slotPopEl.querySelector(".box").scrollTop=0;}}
function openActPopAt(idx){{if(slotEditing||patEditing)return;
 ensureSlotPop();actPopGoIdx(idx);slotPopEl.classList.add("open");}}
function openActPopStart(e){{if(e&&e.preventDefault)e.preventDefault();openActPopAt(0);}}
function openPatternPop(i){{const idx=actPopSteps().findIndex(s=>s.kind==="patExample"&&s.pat===i);
 if(idx>=0)openActPopAt(idx);}}
function openSlotPop(e){{if(slotEditing||patEditing)return;
 if(e&&e.target&&e.target.closest&&e.target.closest("button,label,input"))return;
 const idx=actPopSteps().findIndex(s=>s.kind==="slot"&&s.slot===curSlot&&s.q===curQ);
 if(idx>=0)openActPopAt(idx);}}
document.addEventListener("click",e=>{{if(patEditing||slotEditing)return;
 if(slotPopEl&&slotPopEl.classList.contains("open"))return;
 const row=e.target.closest?e.target.closest("#patterns .patex,#patterns .pathead"):null;
 if(!row||e.target.closest("button,input,select,textarea,a,label"))return;
 openPatternPop(curPat);}});
function closeSlotPop(){{if(slotPopEl)slotPopEl.classList.remove("open");}}
function slotPopMove(d){{actPopGoIdx(actPopIdx+d);}}
function compressImg(f,maxPx){{return new Promise((res,rej)=>{{const url=URL.createObjectURL(f);const im=new Image();
 im.onload=()=>{{URL.revokeObjectURL(url);const sc=Math.min(1,maxPx/Math.max(im.width,im.height));
  const c=document.createElement("canvas");c.width=Math.round(im.width*sc);c.height=Math.round(im.height*sc);
  c.getContext("2d").drawImage(im,0,0,c.width,c.height);res(c.toDataURL("image/jpeg",0.82));}};
 im.onerror=()=>{{URL.revokeObjectURL(url);rej(new Error("讀不到這張圖片"));}};im.src=url;}});}}
async function fbPut(path,val){{const r=await fetch(FB+path,{{method:"PUT",headers:{{"Content-Type":"application/json"}},body:JSON.stringify(val)}});
 if(!r.ok)throw new Error("雲端儲存失敗（"+r.status+"）");return r.json();}}
async function uploadSlotQImg(inp){{const files=[...inp.files];inp.value="";if(!files.length)return;
 const key=slotQImgKey(curSlot,curQ),msg=$("#slotQImgMsg");if(msg)msg.textContent="上傳中…（"+files.length+" 張）";
 try{{const list=slotQImgList(curSlot,curQ);
  for(const f of files){{const data=await compressImg(f,1200);if(!list.includes(data))list.push(data);}}
  await saveSlotImgList(key,list);renderSlot(curSlot,true);paintSlotPop();
  const m2=$("#slotQImgMsg");if(m2)m2.textContent="已存到雲端 ✓ 本題共 "+list.length+" 張";
 }}catch(e){{const m2=$("#slotQImgMsg");if(m2)m2.textContent="失敗："+e.message+"，請再試一次";}}}}
async function deleteSlotQImg(k){{const list=slotQImgList(curSlot,curQ);
 if(k<0||k>=list.length)return;if(!confirm("刪除本題第 "+(k+1)+" 張圖片嗎？"))return;
 list.splice(k,1);try{{await saveSlotImgList(slotQImgKey(curSlot,curQ),list);renderSlot(curSlot,true);paintSlotPop();
  const m=$("#slotQImgMsg");if(m)m.textContent=list.length?("已刪除，本題剩 "+list.length+" 張 ✓"):"本題圖已刪完，回到本段共用圖 ✓";}}
 catch(e){{const m=$("#slotQImgMsg");if(m)m.textContent="刪除失敗："+e.message;}}}}
async function uploadSlotImg(inp){{const files=[...inp.files];inp.value="";if(!files.length)return;
 const key=slotKeys[curSlot],msg=$("#slotImgMsg");if(msg)msg.textContent="上傳中…（"+files.length+" 張）";
 try{{const list=slotImgList(key);
  for(const f of files){{const data=await compressImg(f,1200);if(!list.includes(data))list.push(data);}}
  await saveSlotImgList(key,list);renderSlot(curSlot,true);
  const m2=$("#slotImgMsg");if(m2)m2.textContent="已存到雲端 ✓ 本段共 "+list.length+" 張，其他裝置重新整理就會看到";
 }}catch(e){{const m2=$("#slotImgMsg");if(m2)m2.textContent="失敗："+e.message+"，請再試一次";}}}}
renderSlot(0);loadSlotImgs();loadSlotsCloud();
/* 語序練習：20 題（課文+extra）；答案可編輯，雲端保存 book9unitNOrder，
   逐題 zh/toks/ts、還原寫 tombstone、逐題合併 ts 較新者勝（?room= 分流）。
   舊版只存本機、無 ts 的題目視為最舊本機編輯，雲端為空時遷移上傳；
   有 room 時只讀本教室分流鍵，絕不讀共用版無後綴舊鍵（避免共用編輯滲入教室）。 */
const DEFAULT_QUESTIONS=[...U.lesson.map(s=>[s[0].replace(/[，。：「」]/g,""),s[1]]),...U.extra].slice(0,20)
 .map(q=>({{toks:q[0].split(/\s+/).filter(Boolean),zh:q[1]}}));
const ORDER_CLOUD="/book9unit"+U.n+"Order"+ROOM_SUFFIX+".json";
const OLS="book9u"+U.n+"-order"+ROOM_SUFFIX;
let orderEdited={{}},orderDirty={{}},orderCloudTs=0,orderSaveTimer=null,orderMsg="";
function validQ(q){{return q&&typeof q.zh==="string"&&q.zh.trim()&&Array.isArray(q.toks)&&q.toks.length&&q.toks.every(t=>typeof t==="string"&&t.trim());}}
function normOrderEdited(o){{const out={{}};if(!o||typeof o!=="object")return out;
 Object.keys(o).forEach(k=>{{const e=o[k];if(!e||typeof e!=="object")return;
  if(e.deleted)out[k]={{deleted:true,ts:e.ts||1}};
  else if(validQ(e))out[k]={{zh:e.zh.trim(),toks:e.toks.map(t=>t.trim()),ts:e.ts||1}};}});
 return out;}}
function readOrderLocal(key){{try{{const raw=localStorage.getItem(key);
  if(raw===null)return null;return normOrderEdited(JSON.parse(raw)||{{}});}}catch(_ ){{return null;}}}}
(function(){{let sv=readOrderLocal(OLS);
 orderEdited=sv||{{}};}})();
let QUESTIONS=[];
function rebuildQuestions(){{QUESTIONS=DEFAULT_QUESTIONS.map((q,i)=>validQ(orderEdited[i])?{{toks:orderEdited[i].toks.map(t=>t.trim()),zh:orderEdited[i].zh.trim()}}:{{toks:[...q.toks],zh:q.zh}});}}
rebuildQuestions();
let qi=0,placed=[],done={{}},orderEditing=false,editToks=[];
function shuffled(a){{a=[...a];for(let i=a.length-1;i>0;i--){{const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]];}}return a;}}
let pool=[];
function escHtml(s){{return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");}}
function saveOrderEdited(){{try{{localStorage.setItem(OLS,JSON.stringify(orderEdited));}}catch(_ ){{}}}}
function mergeOrder(cloud){{let localNewer=false;const out={{}},cloudN=normOrderEdited(cloud||{{}});
 const keys=new Set([...Object.keys(cloudN),...Object.keys(orderEdited||{{}})]);
 keys.forEach(k=>{{const c=cloudN[k],l=orderEdited[k];
  if(c)orderCloudTs=Math.max(orderCloudTs,c.ts||0);
  /* 本次開啟後老師改過的題目以本機為準，慢回來的雲端舊資料不能蓋掉 */
  if(l&&(orderDirty[k]||!c||(l.ts||0)>(c.ts||0))){{
   if(orderDirty[k]&&c&&(l.ts||0)<=(c.ts||0))l.ts=(c.ts||0)+1;
   out[k]=l;localNewer=true;}}
  else if(c)out[k]=c;}});
 return {{merged:out,localNewer:localNewer}};}}
function setOrderMsg(t){{orderMsg=t;const el=$("#orderMsg");if(el)el.textContent=t;}}
async function syncOrder(note){{try{{const cloud=(await roomCloudData(FB+ORDER_CLOUD))||{{}};const m=mergeOrder(cloud);
  orderEdited=m.merged;saveOrderEdited();rebuildQuestions();
  if(m.localNewer)await fbPut(ORDER_CLOUD,orderEdited);
  orderDirty={{}};
  if(note)setOrderMsg(note+"・✓ 已保存");
 }}catch(e){{if(note)setOrderMsg(note+"・已保存（本機，雲端失敗，連上網路後再改一次就會同步）");}}}}
async function loadOrderCloud(){{try{{const cloud=(await roomCloudData(FB+ORDER_CLOUD))||{{}};const before=JSON.stringify(QUESTIONS);
  const m=mergeOrder(cloud);orderEdited=m.merged;saveOrderEdited();rebuildQuestions();
  if(m.localNewer){{try{{await fbPut(ORDER_CLOUD,orderEdited);}}catch(_ ){{}}}}
  if(JSON.stringify(QUESTIONS)!==before&&!orderEditing)renderQ();
 }}catch(_ ){{}}}}
function saveOrderCloud(note){{setOrderMsg(note+"・保存到雲端中…");
 clearTimeout(orderSaveTimer);orderSaveTimer=setTimeout(()=>syncOrder(note),600);}}
function renderQ(){{const q=QUESTIONS[qi];placed=[];pool=shuffled(q.toks.map((t,i)=>({{t,i}})));
 $("#qTitle").textContent="第 "+(qi+1)+" / "+QUESTIONS.length+" 題"+((orderEditing&&validQ(orderEdited[qi]))?"（已修改）":"");
 $("#qZh").textContent=q.zh;$("#orderMsg").textContent="";
 $("#score").textContent="得分 "+Object.values(done).filter(Boolean).length+" / "+QUESTIONS.length;
 if(orderEditing)renderOrderEdit();
 drawToks();}}
function drawToks(){{const q=QUESTIONS[qi];
 $("#ansBox").innerHTML=placed.map((p,k)=>'<button class="tok" draggable="true" data-pos="'+k+'" title="拖曳調整順序，點一下拿掉" onclick="unplace('+k+')" ondragstart="tokDragStart(event,\'placed\','+k+')" ondragend="tokDragEnd()" onpointerdown="tokPointerDown(event,\'placed\','+k+')">'+escHtml(p.t)+'</button>').join("")||'<span class="small">把下方詞彙卡拖進來，或點一下排進來（排錯點卡片可拿掉）</span>';
 $("#tokBox").innerHTML=pool.map((p,k)=>placed.includes(p)?"":'<button class="tok" draggable="true" data-pool="'+k+'" title="拖曳到上方答案框，或點一下排進去" onclick="place('+k+')" ondragstart="tokDragStart(event,\'pool\','+k+')" ondragend="tokDragEnd()" onpointerdown="tokPointerDown(event,\'pool\','+k+')">'+escHtml(p.t)+'</button>').join("");}}
let dragSrc=null,suppressClickUntil=0,ptrDrag=null;
function place(k){{if(Date.now()<suppressClickUntil)return;placed.push(pool[k]);drawToks();}}
function unplace(k){{if(Date.now()<suppressClickUntil)return;placed.splice(k,1);drawToks();}}
function insertPlaced(k,at){{if(!pool[k]||placed.includes(pool[k]))return false;at=Math.max(0,Math.min(at,placed.length));placed.splice(at,0,pool[k]);return true;}}
function movePlaced(from,at){{if(from<0||from>=placed.length)return false;at=Math.max(0,Math.min(at,placed.length));if(at===from||at===from+1)return false;const p=placed.splice(from,1)[0];if(at>from)at--;placed.splice(at,0,p);return true;}}
function dropIndexAt(x,y){{const cards=$$("#ansBox button.tok");for(let i=0;i<cards.length;i++){{const r=cards[i].getBoundingClientRect();if(y<r.top)return i;if(y<=r.bottom&&x<r.left+r.width/2)return i;}}return cards.length;}}
function markDrop(at){{$$("#ansBox button.tok").forEach((c,i)=>c.classList.toggle("dropbefore",i===at));$("#ansBox").classList.toggle("dropend",at>=placed.length);}}
function clearDrop(){{$$("#ansBox button.tok").forEach(c=>c.classList.remove("dropbefore"));$("#ansBox").classList.remove("dragover","dropend");const t=$("#tokBox");if(t)t.classList.remove("dragover");}}
function applyDrop(x,y){{if(!dragSrc)return false;const at=dropIndexAt(x,y);const ok=dragSrc.type==="pool"?insertPlaced(dragSrc.idx,at):movePlaced(dragSrc.idx,at);if(ok)drawToks();return ok;}}
function tokDragStart(e,type,idx){{dragSrc={{type:type,idx:idx}};try{{e.dataTransfer.effectAllowed="move";e.dataTransfer.setData("text/plain",type+":"+idx);}}catch(_ ){{}}e.currentTarget.classList.add("dragging");}}
function tokDragEnd(){{dragSrc=null;clearDrop();$$("button.tok.dragging").forEach(c=>c.classList.remove("dragging"));}}
function setupTokDnd(){{const a=$("#ansBox"),t=$("#tokBox");if(!a||!t||a.dataset.dnd)return;a.dataset.dnd="1";
 a.addEventListener("dragover",e=>{{if(!dragSrc)return;e.preventDefault();try{{e.dataTransfer.dropEffect="move";}}catch(_ ){{}}a.classList.add("dragover");markDrop(dropIndexAt(e.clientX,e.clientY));}});
 a.addEventListener("dragleave",e=>{{if(!a.contains(e.relatedTarget))clearDrop();}});
 a.addEventListener("drop",e=>{{e.preventDefault();applyDrop(e.clientX,e.clientY);tokDragEnd();}});
 t.addEventListener("dragover",e=>{{if(!dragSrc||dragSrc.type!=="placed")return;e.preventDefault();t.classList.add("dragover");}});
 t.addEventListener("dragleave",()=>t.classList.remove("dragover"));
 t.addEventListener("drop",e=>{{e.preventDefault();if(dragSrc&&dragSrc.type==="placed"){{placed.splice(dragSrc.idx,1);drawToks();}}tokDragEnd();}});}}
function tokPointerDown(e,type,idx){{if(e.pointerType==="mouse")return;
 ptrDrag={{type:type,idx:idx,x0:e.clientX,y0:e.clientY,active:false,ghost:null,el:e.currentTarget,id:e.pointerId}};
 const move=ev=>{{if(!ptrDrag||ev.pointerId!==ptrDrag.id)return;
  if(!ptrDrag.active){{if(Math.hypot(ev.clientX-ptrDrag.x0,ev.clientY-ptrDrag.y0)<8)return;
   ptrDrag.active=true;dragSrc={{type:ptrDrag.type,idx:ptrDrag.idx}};
   const g=ptrDrag.el.cloneNode(true);g.className="tok dragghost";g.removeAttribute("onclick");
   g.style.width=ptrDrag.el.getBoundingClientRect().width+"px";document.body.appendChild(g);
   ptrDrag.ghost=g;ptrDrag.el.classList.add("dragging");}}
  ev.preventDefault();const g=ptrDrag.ghost;
  g.style.left=(ev.clientX-g.offsetWidth/2)+"px";g.style.top=(ev.clientY-g.offsetHeight/2)+"px";
  const a=$("#ansBox"),r=a.getBoundingClientRect();
  const over=ev.clientX>=r.left&&ev.clientX<=r.right&&ev.clientY>=r.top&&ev.clientY<=r.bottom;
  if(over){{a.classList.add("dragover");markDrop(dropIndexAt(ev.clientX,ev.clientY));}}else clearDrop();}};
 const up=ev=>{{document.removeEventListener("pointermove",move);document.removeEventListener("pointerup",up);document.removeEventListener("pointercancel",up);
  if(ptrDrag&&ptrDrag.active){{suppressClickUntil=Date.now()+350;
   const a=$("#ansBox"),r=a.getBoundingClientRect(),t=$("#tokBox"),tr=t.getBoundingClientRect();
   if(ev.clientX>=r.left&&ev.clientX<=r.right&&ev.clientY>=r.top&&ev.clientY<=r.bottom)applyDrop(ev.clientX,ev.clientY);
   else if(dragSrc&&dragSrc.type==="placed"&&ev.clientX>=tr.left&&ev.clientX<=tr.right&&ev.clientY>=tr.top&&ev.clientY<=tr.bottom){{placed.splice(dragSrc.idx,1);drawToks();}}
   if(ptrDrag.ghost)ptrDrag.ghost.remove();tokDragEnd();}}
  ptrDrag=null;}};
 document.addEventListener("pointermove",move,{{passive:false}});
 document.addEventListener("pointerup",up);document.addEventListener("pointercancel",up);}}
function checkOrder(){{const q=QUESTIONS[qi];
 if(placed.length<q.toks.length){{$("#orderMsg").textContent="還沒排完喔";return;}}
 const ok=placed.every((p,i)=>p.t===q.toks[i]);
 const right=placed.filter((p,i)=>p.t===q.toks[i]).length;
 done[qi]=ok;$("#score").textContent="得分 "+Object.values(done).filter(Boolean).length+" / "+QUESTIONS.length;
 if(ok){{$("#orderMsg").textContent="答對了！🎉";confetti();}}
 else $("#orderMsg").textContent="有 "+right+" 張卡位置正確，再試試看。";}}
function resetOrder(){{placed=[];drawToks();$("#orderMsg").textContent="";}}
function showAns(){{$("#orderMsg").textContent="答案："+glossSep(QUESTIONS[qi].toks.join(" "));}}
function moveQ(d){{qi=(qi+d+QUESTIONS.length)%QUESTIONS.length;renderQ();}}
function toggleOrderEdit(){{
 if(orderEditing){{if(!saveOrderQ(true))return; /* 完成編輯即儲存，驗證不過留在編輯 */
  orderEditing=false;setEditSwitch($("#orderEditBtn"),"編輯答案",false,"編輯本題答案");$("#qTitle").textContent="第 "+(qi+1)+" / "+QUESTIONS.length+" 題";
  $("#orderEdit").style.display="none";return;}}
 orderEditing=true;setEditSwitch($("#orderEditBtn"),"編輯答案",true,"編輯本題答案");$("#qTitle").textContent="第 "+(qi+1)+" / "+QUESTIONS.length+" 題"+(validQ(orderEdited[qi])?"（已修改）":"");
 $("#orderEdit").style.display="block";editToks=[...QUESTIONS[qi].toks];renderOrderEdit();}}
function renderOrderEdit(){{const q=QUESTIONS[qi];
 $("#orderEdit").innerHTML='<div class="ordedit"><b style="color:var(--dark)">編輯第 '+(qi+1)+' 題答案</b>'
 +'<label>中文句子</label><input type="text" id="ordZh" value="'+escHtml(q.zh)+'">'
 +'<label>正確手語語序（詞彙卡可改字、← → 移動、✕ 刪除）</label><div class="ordtoks">'
 +editToks.map((t,k)=>'<span class="ordtok"><button onclick="moveEditTok('+k+',-1)" title="往前移">←</button>'
   +'<input type="text" value="'+escHtml(t)+'" oninput="editTokText('+k+',this.value)" onchange="editTokText('+k+',this.value)">'
   +'<button onclick="moveEditTok('+k+',1)" title="往後移">→</button>'
   +'<button onclick="delEditTok('+k+')" title="刪除這個詞">✕</button></span>').join("")
 +'</div><div class="ordadd"><input type="text" id="ordNewTok" placeholder="新增詞彙（可一次輸入多個，用空白分開）">'
 +'<button onclick="addEditTok()">＋新增詞彙</button></div>'
 +'<p class="small" id="ordEditMsg" style="font-weight:700;color:var(--dark)"></p>'
 +'<div><button class="primary" onclick="saveOrderQ()">儲存本題答案</button>'
 +'<button onclick="resetOrderQ()">還原預設</button></div>'
 +'</div>';}}
function syncEditToks(){{const inps=$$("#orderEdit .ordtok input");editToks.length=inps.length;inps.forEach((inp,k)=>{{editToks[k]=inp.value.trim();}});}}
function editTokText(k,v){{editToks[k]=v.trim();}}
function moveEditTok(k,d){{syncEditToks();const j=k+d;if(j<0||j>=editToks.length)return;
 [editToks[k],editToks[j]]=[editToks[j],editToks[k]];renderOrderEdit();}}
function delEditTok(k){{syncEditToks();editToks.splice(k,1);renderOrderEdit();}}
function addEditTok(){{syncEditToks();const v=$("#ordNewTok").value.trim();if(!v)return;
 editToks.push(...v.split(/\s+/).filter(Boolean));renderOrderEdit();}}
function closeOrderEdit(){{orderEditing=false;setEditSwitch($("#orderEditBtn"),"編輯答案",false,"編輯本題答案");const _qt=$("#qTitle");if(_qt)_qt.textContent="第 "+(qi+1)+" / "+QUESTIONS.length+" 題";
 $("#orderEdit").style.display="none";}}
function saveOrderQ(fromFinish){{syncEditToks();
 const zh=$("#ordZh").value.trim(),toks=editToks.map(t=>t.trim()).filter(Boolean);
 if(!zh||!toks.length){{const m="中文句子和語序詞彙都不能空白喔";$("#orderMsg").textContent=m;
  const em=$("#ordEditMsg");if(em)em.textContent=m;return false;}}
 const d=DEFAULT_QUESTIONS[qi];
 const ts=Math.max(Date.now(),((orderEdited[qi]||{{}}).ts||0)+1,orderCloudTs+1);
 orderEdited[qi]=(zh===d.zh&&toks.join(" ")===d.toks.join(" "))
  ?{{deleted:true,ts:ts}}:{{zh:zh,toks:toks,ts:ts}};
 orderDirty[qi]=true;
 QUESTIONS[qi]={{zh:zh,toks:[...toks]}};saveOrderEdited();delete done[qi];
 /* 儲存後關閉編輯框，確認訊息就在下方看得到（之前框不關、訊息在畫面外，
    老師以為沒存到） */
 closeOrderEdit();renderQ();
 saveOrderCloud("本題答案");
 const om=$("#orderMsg");if(om&&om.scrollIntoView)om.scrollIntoView({{block:"nearest"}});
 return true;}}
function resetOrderQ(){{if(!confirmRestore("答案（語序練習第 "+(qi+1)+" 題）"))return false;orderEdited[qi]={{deleted:true,ts:Math.max(Date.now(),((orderEdited[qi]||{{}}).ts||0)+1,orderCloudTs+1)}};
 orderDirty[qi]=true;
 QUESTIONS[qi]={{zh:DEFAULT_QUESTIONS[qi].zh,toks:[...DEFAULT_QUESTIONS[qi].toks]}};
 saveOrderEdited();delete done[qi];editToks=[...QUESTIONS[qi].toks];
 if(orderEditing)closeOrderEdit();renderQ();
 saveOrderCloud("已還原預設答案");}}
renderQ();setupTokDnd();loadOrderCloud();
/* task card */
const LS="book9u"+U.n+"-task"+ROOM_SUFFIX;
const DEFAULT_CATS=JSON.parse(JSON.stringify(U.cats)),DEFAULT_RULES=JSON.parse(JSON.stringify(U.rules||[]));
let sel=U.cats.map(()=>0),edited={{}},editing=false,catEditing=false,localTs=0,scriptDirty=false;
function validCats(c){{return Array.isArray(c)&&c.length===DEFAULT_CATS.length&&c.every(x=>Array.isArray(x)&&typeof x[0]==="string"&&x[0].trim()&&Array.isArray(x[1])&&x[1].length&&x[1].every(o=>typeof o==="string"&&o.trim()));}}
function applyCats(c,r){{if(validCats(c))U.cats=JSON.parse(JSON.stringify(c));if(Array.isArray(r))U.rules=JSON.parse(JSON.stringify(r));}}
function catsEdited(){{return JSON.stringify(U.cats)!==JSON.stringify(DEFAULT_CATS);}}
try{{const s=JSON.parse(localStorage.getItem(LS)||"null");
 if(s){{applyCats(s.cats,s.rules);sel=s.sel||sel;edited=s.edited||{{}};localTs=s.ts||0;
  if(s.custom)s.custom.forEach((l,i)=>{{if(!edited[i])edited[i]=l;}});}}}}catch(_ ){{}}
function fill(t){{return t.replace(/\{{(\d+)\}}/g,(_,i)=>U.cats[+i][1][sel[+i]]);}}
function escRe(x){{return x.replace(/[.*+?^${{}}()|[\]\\]/g,"\\$&");}}
function tplRe(t){{return new RegExp("^"+t.split(/(\{{\d+\}})/).map(p=>{{const m=p.match(/^\{{(\d+)\}}$/);
 return m?"(?:"+U.cats[+m[1]][1].map(escRe).join("|")+")":escRe(p);}}).join("")+"$");}}
function isTplLine(l,i){{const t=U.script[i];return !!l&&tplRe(t[1]).test(l.g)&&tplRe(t[2]).test(l.z);}}
function cleanEdited(){{Object.keys(edited).forEach(i=>{{if(isTplLine(edited[i],+i))delete edited[i];}});return balanceEditedRoles();}}
/* Edited lines keep their text/order, but their saved role may come from the old
   unbalanced script. Reassign each edited line to the balanced default speaker
   for its position so the two students alternate evenly. There is no role-edit
   UI on unit pages, so a stored role is a stale snapshot, not a user choice. */
function balanceEditedRoles(){{let changed=false;Object.keys(edited).forEach(k=>{{const i=+k;
 if(U.script[i]&&edited[i]&&typeof edited[i]==="object"&&edited[i].role!==U.script[i][0]){{edited[i].role=U.script[i][0];changed=true;}}}});return changed;}}
cleanEdited();
function substEdited(t,i){{
 const refs=new Set([...(U.script[i][1]+U.script[i][2]).matchAll(/\{{(\d+)\}}/g)].map(m=>+m[1]));
 let cand=[];
 const ALIAS_SUB={{"熱很":"太熱","熱":"太熱","冷很":"太冷","冷":"太冷"}};
 U.cats.forEach((c,ci)=>{{c[1].forEach(o=>{{
   if(!refs.has(ci)&&o.length<2)return;
   cand.push({{ci:ci,o:o,ref:refs.has(ci)?0:1}});
   Object.keys(ALIAS_SUB).forEach(a=>{{if(ALIAS_SUB[a]===o)cand.push({{ci:ci,o:a,ref:refs.has(ci)?0:1}});}});}});}});
 cand.sort((a,b)=>b.o.length-a.o.length||a.ref-b.ref||a.ci-b.ci);
 const seenOpt=new Set();
 cand=cand.filter(cd=>{{if(seenOpt.has(cd.o))return false;seenOpt.add(cd.o);return true;}});
 let out="",p=0;
 while(p<t.length){{
  const ph=t.slice(p).match(/^\{{\d+\}}/);
  if(ph){{out+=ph[0];p+=ph[0].length;continue;}}
  let hit=null,hitLen=0;
  for(const cd of cand){{
   let q=p,ok=true;
   for(let k=0;k<cd.o.length;k++){{
    if(k>0&&cd.o[k]!==" "){{while(q<t.length&&t[q]===" ")q++;}}
    if(t[q]!==cd.o[k]){{ok=false;break;}}
    q++;}}
   if(ok){{hit=cd;hitLen=q-p;break;}}}}
  if(hit){{const target=U.cats[hit.ci][1][sel[hit.ci]];
   out+=(hit.o===target?t.slice(p,p+hitLen):target);p+=hitLen;}}
  else{{out+=t[p];p++;}}}}
 return out;}}
/* logic-constraints: dependency rules so every random/picked combination is a coherent dialogue.
   allow: if cat i is one of iv, cat j must be one of jv.  neq: cats c[0],c[1] must differ.
   fixSel repairs violations by adjusting the side the user did not just pick (auto-adjust),
   and cats already repaired in this pass are protected so repairs propagate instead of looping. */
function ruleBad(r){{
 if(r.t==="neq")return U.cats[r.c[0]][1][sel[r.c[0]]]===U.cats[r.c[1]][1][sel[r.c[1]]];
 if(r.t==="allow")return r.iv.includes(U.cats[r.i][1][sel[r.i]])&&!r.jv.includes(U.cats[r.j][1][sel[r.j]]);
 return false;}}
function setAllowed(ci,vals,randomize){{
 const opts=U.cats[ci][1],idxs=vals.map(v=>opts.indexOf(v)).filter(x=>x>=0);
 if(!idxs.length||idxs.includes(sel[ci]))return false;
 sel[ci]=randomize?idxs[Math.floor(Math.random()*idxs.length)]
  :idxs.reduce((b,x)=>Math.abs(x-sel[ci])<Math.abs(b-sel[ci])?x:b,idxs[0]);
 return true;}}
function fixSel(changed,randomize){{
 sel=sel.map((s,i)=>Math.max(0,Math.min(U.cats[i][1].length-1,s|0)));
 const prot=new Set(changed>=0?[changed]:[]);let adjusted=false;
 for(let iter=0;iter<60;iter++){{
  let any=false;
  for(const r of (U.rules||[])){{
   if(!ruleBad(r))continue;any=true;adjusted=true;let target;
   if(r.t==="neq"){{
    target=prot.has(r.c[0])?r.c[1]:prot.has(r.c[1])?r.c[0]:r.c[1];
    const other=target===r.c[0]?r.c[1]:r.c[0],ov=U.cats[other][1][sel[other]];
    setAllowed(target,U.cats[target][1].filter(o=>o!==ov),randomize);
   }}else if(prot.has(r.j)&&!prot.has(r.i)){{
    target=r.i;const curJ=U.cats[r.j][1][sel[r.j]];
    const ok=U.cats[r.i][1].filter(val=>(U.rules||[]).every(rr=>
     !(rr.t==="allow"&&rr.i===r.i&&rr.j===r.j&&rr.iv.includes(val))||rr.jv.includes(curJ)));
    setAllowed(r.i,ok,randomize);
   }}else{{target=r.j;setAllowed(r.j,r.jv,randomize);}}
   prot.add(target);
  }}
  if(!any)break;
 }}
 return adjusted;}}
/* end logic-constraints */
function scriptLines(){{return U.script.map((l,i)=>edited[i]
 ?{{role:l[0],g:fill(substEdited(edited[i].g,i)),z:fill(substEdited(edited[i].z,i))}}
 :{{role:l[0],g:fill(l[1]),z:fill(l[2])}});}}
const SCRIPT_CLOUD="/book9unit"+U.n+"Script"+ROOM_SUFFIX+".json";
let saveTimer=null;
function save(note){{scriptDirty=true;localTs=Date.now();
 try{{localStorage.setItem(LS,JSON.stringify({{sel,edited,cats:U.cats,rules:U.rules,ts:localTs}}));}}catch(_ ){{}}
 $("#saveMsg").textContent=(note?note+"・":"")+"保存到雲端中…";
 clearTimeout(saveTimer);
 saveTimer=setTimeout(async()=>{{const payload={{sel:[...sel],edited:JSON.parse(JSON.stringify(edited)),cats:JSON.parse(JSON.stringify(U.cats)),rules:JSON.parse(JSON.stringify(U.rules||[])),ts:localTs}};
  try{{await fbPut(SCRIPT_CLOUD,payload);
   $("#saveMsg").textContent=(note?note+"・":"")+"✓ 已保存";
  }}catch(e){{$("#saveMsg").textContent=(note?note+"・":"")+"已保存（本機，雲端失敗，連上網路後再改一次就會同步）";}}}},600);}}
async function loadScriptCloud(){{try{{const d=await roomCloudData(FB+SCRIPT_CLOUD);
  if(scriptDirty)return; /* user already changed something: keep theirs, save() will push */
  if(d&&Array.isArray(d.sel)&&d.edited&&typeof d.edited==="object"){{
   if((d.ts||0)>=localTs){{applyCats(d.cats,d.rules);sel=d.sel;edited=d.edited;localTs=d.ts||0;const migrated=cleanEdited();fixSel(-1,false);
    try{{localStorage.setItem(LS,JSON.stringify({{sel,edited,cats:U.cats,rules:U.rules,ts:localTs}}));}}catch(_ ){{}}
    renderCats();renderScript();
    if(migrated)save("已自動平均對話角色");else $("#saveMsg").textContent="已載入雲端劇本 ✓";}}
   else save(); /* local is newer (offline edits): push it up */
  }}else if(localTs)save(); /* nothing in cloud yet: upload local */
 }}catch(e){{if(!scriptDirty)$("#saveMsg").textContent="雲端讀取失敗，使用本機保存";}}}}
function renderCats(){{$("#cats").innerHTML=U.cats.map((c,i)=>'<div class="cat"><b>'+escHtml(c[0])+'：</b>'+
 c[1].map((o,j)=>'<button class="'+(sel[i]===j?"sel":"")+'" onclick="pick('+i+','+j+')">'+escHtml(o)+'</button>').join("")+"</div>").join("");
 const m=$("#catMark");if(m)m.textContent=(catEditing&&catsEdited())?"（詞彙已修改）":"";if(catEditing&&!_catLive)renderCatEdit();}}
function renderScript(){{const lines=scriptLines(),seen={{}};$("#lineCount").textContent=lines.length;
 $("#scriptBox").innerHTML=lines.map((l,i)=>'<div class="line '+roleClass(l.role,seen)+'"><span class="role">'+l.role+'</span><div style="flex:1">'+
  (editing?(edited[i]?'<div class="small editmark">（已修改）</div>':"")+'<input data-line="'+i+':g" value="'+l.g.replace(/"/g,"&quot;")+'" oninput="editLine('+i+',\'g\',this.value)"><input data-line="'+i+':z" value="'+l.z.replace(/"/g,"&quot;")+'" oninput="editLine('+i+',\'z\',this.value)">'
          :'<div class="g">'+escHtml(glossSep(l.g))+'</div><div class="z">'+escHtml(l.z)+'</div>')+"</div></div>").join("");
 $("#roleLegend").innerHTML=Object.keys(seen).map(r=>'<span class="line r'+seen[r]+'"><span class="role">'+r+'</span></span>').join("");}}
function pick(i,j){{cleanEdited();sel[i]=j;const adj=fixSel(i,false);renderCats();renderScript();save(adj?"已自動調整成合邏輯的組合":"");}}
function randomCats(){{cleanEdited();sel=U.cats.map(c=>Math.floor(Math.random()*c[1].length));fixSel(-1,true);renderCats();renderScript();save();}}
function resetScript(){{if(!confirmRestore("劇本"))return false;edited={{}};renderScript();save();}}
function toggleEdit(){{
 if(editing){{document.querySelectorAll("[data-line]").forEach(inp=>{{const[i,k]=inp.dataset.line.split(":");editLine(+i,k,inp.value);}});
  editing=false;setEditSwitch($("#editBtn"),"編輯劇本",false);renderScript();save();return;}}
 editing=true;setEditSwitch($("#editBtn"),"編輯劇本",true);renderScript();}}
function toggleCatEdit(){{catEditing=!catEditing;const _cm=$("#catMark");if(_cm)_cm.textContent=(catEditing&&catsEdited())?"（詞彙已修改）":"";setEditSwitch($("#catEditBtn"),"編輯詞彙",catEditing);$("#catEdit").style.display=catEditing?"":"none";if(catEditing)renderCatEdit();}}
function renderCatEdit(){{$("#catEdit").innerHTML=''+U.cats.map((c,i)=>'<div class="cat"><input value="'+escHtml(c[0])+'" oninput="renameCat('+i+',this.value,true)" onchange="renameCat('+i+',this.value)" style="font-weight:700;max-width:170px">：'+c[1].map((o,j)=>'<span style="white-space:nowrap"><input value="'+escHtml(o)+'" oninput="renameOpt('+i+','+j+',this.value,true)" onchange="renameOpt('+i+','+j+',this.value)" style="max-width:120px"><button onclick="delOpt('+i+','+j+')" title="刪除這個選項">✕</button></span>').join(" ")+' <span style="white-space:nowrap"><input id="newOpt'+i+'" placeholder="新增選項" style="max-width:120px"><button onclick="addOpt('+i+')">＋新增</button></span></div>').join("");}}
function catFail(msg){{$("#saveMsg").textContent=msg;}}
let _catLive=false;
function afterCatChange(note){{cleanEdited();fixSel(-1,false);
 const keep=_catLive;_catLive=true;renderCats();_catLive=keep; /* live 時不重繪編輯框，焦點/按鈕不遺失 */
 renderScript();save(note||"詞彙已更新");}}
function renameCat(i,v,live){{const t=v.trim();
 if(!t){{if(!live)catFail("類別名稱不能空白");return;}}
 if(U.cats[i][0]===t)return;U.cats[i][0]=t;afterCatChange();}}
function renameOpt(i,j,v,live){{v=v.trim();const old=U.cats[i][1][j];
 if(!v){{if(!live)catFail("選項不能空白");return;}}
 if(v===old)return;
 if(U.cats[i][1].includes(v)){{if(!live)catFail("這個類別已有相同選項");return;}}
 U.cats[i][1][j]=v;
 (U.rules||[]).forEach(r=>{{["iv","jv"].forEach(k=>{{if(Array.isArray(r[k]))r[k]=r[k].map(x=>x===old&&((k==="iv"&&r.i===i)||(k==="jv"&&r.j===i))?v:x);}});}});
 afterCatChange();}}
function addOpt(i){{const v=$("#newOpt"+i).value.trim();if(!v)return catFail("請先輸入要新增的選項");
 if(U.cats[i][1].includes(v))return catFail("這個類別已有相同選項");
 U.cats[i][1].push(v);afterCatChange("已新增選項");}}
function delOpt(i,j){{if(U.cats[i][1].length<=1)return catFail("每個類別至少保留一個選項");
 const old=U.cats[i][1][j],cur=U.cats[i][1][sel[i]];
 U.cats[i][1].splice(j,1);
 U.rules=(U.rules||[]).filter(r=>{{["iv","jv"].forEach(k=>{{if(Array.isArray(r[k])&&((k==="iv"&&r.i===i)||(k==="jv"&&r.j===i)))r[k]=r[k].filter(x=>x!==old);}});
  return !(r.t==="allow"&&((r.i===i&&!r.iv.length)||(r.j===i&&!r.jv.length)));}});
 sel[i]=Math.max(0,U.cats[i][1].indexOf(cur));afterCatChange("已刪除選項");}}
function resetCats(){{if(!confirmRestore("任務卡詞彙"))return false;const cur=U.cats.map((c,i)=>c[1][sel[i]]);
 U.cats=JSON.parse(JSON.stringify(DEFAULT_CATS));U.rules=JSON.parse(JSON.stringify(DEFAULT_RULES));
 sel=U.cats.map((c,i)=>Math.max(0,c[1].indexOf(cur[i])));afterCatChange("已還原預設詞彙");}}
function unfill(t,i){{const refs=[...new Set([...(U.script[i][1]+U.script[i][2]).matchAll(/\{{(\d+)\}}/g)].map(m=>+m[1]))];
 refs.sort((a,b)=>U.cats[b][1][sel[b]].length-U.cats[a][1][sel[a]].length);
 const ALIAS_SUB={{"熱很":"太熱","熱":"太熱","冷很":"太冷","冷":"太冷"}};
 refs.forEach(c=>{{t=t.split(U.cats[c][1][sel[c]]).join("{{"+c+"}}");
  Object.keys(ALIAS_SUB).forEach(a=>{{if(ALIAS_SUB[a]===U.cats[c][1][sel[c]])t=t.split(a).join("{{"+c+"}}");}});}});return t;}}
function editLine(i,k,v){{const cur=edited[i]||{{role:U.script[i][0],g:U.script[i][1],z:U.script[i][2]}};
 cur.role=U.script[i][0];cur[k]=unfill(v,i);edited[i]=cur;
 if(cur.g===U.script[i][1]&&cur.z===U.script[i][2])delete edited[i];save();}}
fixSel(-1,false);renderCats();renderScript();loadScriptCloud();
</script><style>
nav a.tab-on{{background:var(--accent,#7c5cbf)!important;color:#fff!important;border-color:var(--accent,#7c5cbf)!important;font-weight:800}}
.tab-hidden{{display:none!important}}
nav button.proj-btn{{flex:none;font:inherit;font-size:14px;font-weight:800;padding:8px 14px;border-radius:999px;border:1.5px solid var(--accent,#7c5cbf);background:#fff;color:var(--dark,#333876);cursor:pointer;white-space:nowrap}}
nav button.proj-btn.on{{background:var(--accent,#7c5cbf);color:#fff}}
body.proj-big .sent .g,body.proj-big .sent .g .tok{{font-size:27px;line-height:1.55}}
body.proj-big .sent .z{{font-size:21px;line-height:1.6}}
body.proj-big .card .w{{font-size:30px}}
body.proj-big .qa .q .g{{font-size:clamp(34px,5vw,48px);line-height:1.5}}
body.proj-big .qa .q .z{{font-size:26px;line-height:1.6}}
body.proj-big .qa .a .g{{font-size:clamp(32px,4.4vw,43px);line-height:1.5}}
body.proj-big .qa .a .z{{font-size:25px;line-height:1.6}}
body.proj-big .slotdesc{{font-size:27px;line-height:1.65}}
body.proj-big .patex .g{{font-size:clamp(34px,5.4vw,48px);line-height:1.5}}
body.proj-big .patex .z{{font-size:clamp(26px,4vw,34px);line-height:1.6}}
body.proj-big button.tok{{font-size:25px;padding:12px 18px}}
body.proj-big .line .g{{font-size:24px;line-height:1.6}}
body.proj-big .line .z,body.proj-big .line .t{{font-size:20px;line-height:1.6}}
body.proj-big .role,body.proj-big .role-tag{{font-size:17px}}
body.proj-big #qZh{{font-size:27px;line-height:1.6}}
body.proj-big .cat,body.proj-big .opt{{font-size:19px}}
body.proj-big .sec-desc{{font-size:18px;line-height:1.7}}
body.proj-big .sec-head h2,body.proj-big h2{{font-size:clamp(27px,5.6vw,36px)}}
body.proj-big .task-card .body{{font-size:clamp(21px,4.4vw,26px);line-height:1.65}}
body.proj-big .task-card .gloss .g{{font-size:clamp(25px,5.6vw,33px);line-height:1.55}}
body.proj-big .task-card .gloss .t{{font-size:21px}}
body.proj-big .script-line .g{{font-size:clamp(23px,5vw,29px);line-height:1.6}}
body.proj-big .script-line .t{{font-size:20px;line-height:1.6}}
body.proj-big .culture-card p,body.proj-big .culture-explain p,body.proj-big .culture-explain ul,body.proj-big .howto ol{{font-size:20px;line-height:1.75}}
body.proj-big .discuss-q{{font-size:clamp(24px,5.2vw,30px);line-height:1.55}}
body.proj-big #pop .word{{font-size:52px}}
body.proj-big #pop .ex .g{{font-size:32px;line-height:1.55}}
body.proj-big #pop .ex .z{{font-size:25px;line-height:1.6}}
body.proj-big .line .g,body.proj-big .qa .g,body.proj-big .patex .g,body.proj-big .script-line .g{{overflow-wrap:anywhere}}

@media(max-width:640px){{body.proj-big .sent .g,body.proj-big .sent .g .tok{{font-size:24px}}body.proj-big .line .g{{font-size:22px}}body.proj-big .card .w{{font-size:26px}}body.proj-big button.tok{{font-size:22px;padding:10px 14px}}body.proj-big #pop .word{{font-size:44px}}}}

#scriptBox .line,#scriptBox .script-line{{cursor:pointer}}
.patex{{cursor:pointer}}#dlgPop{{position:fixed;inset:0;background:rgba(34,28,41,.45);backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);display:none;place-items:center;z-index:95;padding:16px;box-sizing:border-box}}
#dlgPop.open{{display:grid}}
#dlgPop .box{{background:#fff;border-radius:24px;padding:26px 28px 18px;max-width:760px;width:100%;max-height:94dvh;overflow-y:auto;scrollbar-width:none;box-sizing:border-box;text-align:center;position:relative;box-shadow:0 24px 70px rgba(34,28,41,.45);border-left:6px solid #b9cde4}}
#dlgPop .box::-webkit-scrollbar{{display:none;width:0;height:0}}
#dlgPop .rolepill{{display:inline-block;border-radius:999px;padding:6px 22px;font-size:19px;font-weight:900;color:#fff;background:#7797bc}}
#dlgPop .g{{font-size:clamp(30px,5.2vw,44px);font-weight:900;line-height:1.55;margin:22px 0 6px;overflow-wrap:anywhere;white-space:pre-wrap}}
#dlgPop .z{{font-size:clamp(20px,3vw,26px);color:#6b6f79;margin:12px 0 4px;line-height:1.6;white-space:pre-wrap}}
#dlgPop .popnav{{position:sticky;bottom:-1px;display:flex;align-items:center;justify-content:space-between;gap:10px;margin-top:18px;padding:12px 2px 2px;background:#fff}}
#dlgPop .popnav button{{min-height:48px;padding:8px 20px;border-radius:999px;font-size:17px;font-weight:800;margin:0;flex:1;max-width:220px;cursor:pointer}}
#dlgPop .popnav button:disabled{{opacity:.35;cursor:default}}
#dlgPop .popcount{{color:#6b6f79;font-size:15px;font-weight:800;white-space:nowrap}}
#dlgPop .x{{position:absolute;top:12px;right:12px;width:44px;height:44px;padding:0;margin:0;border-radius:50%;font-size:22px;line-height:1;cursor:pointer}}
body.proj-big #dlgPop .g{{font-size:clamp(38px,6vw,56px)}}
body.proj-big #dlgPop .z{{font-size:30px}}
body.proj-big #dlgPop .rolepill{{font-size:23px}}
.dlgpop-hint{{color:#8b91a1;font-size:14.5px;margin:6px 0 10px}}
/* 綜合活動練習彈窗（2026-12-26）：圖上、題下、答案先隱藏 */
.qa.slotclick{{cursor:pointer}}
#slotPop{{position:fixed;inset:0;background:rgba(34,28,41,.45);backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);display:none;place-items:center;z-index:96;padding:14px;box-sizing:border-box}}
#slotPop.open{{display:grid}}
#slotPop .box{{background:#fff;border-radius:24px;padding:18px 22px 14px;max-width:760px;width:100%;max-height:94dvh;overflow-y:auto;scrollbar-width:none;box-sizing:border-box;text-align:center;position:relative;box-shadow:0 24px 70px rgba(34,28,41,.45)}}
#slotPop .box::-webkit-scrollbar{{display:none;width:0;height:0}}
#slotPop .badge2{{display:inline-block;background:var(--c1,#f1edf6);color:var(--dark,#333876);border-radius:999px;padding:5px 16px;font-size:15px;font-weight:800}}
#slotPop .popsecs{{display:flex;gap:6px;justify-content:center;margin-top:10px;overflow-x:auto;scrollbar-width:none;padding:1px}}
#slotPop .popsecs::-webkit-scrollbar{{display:none;width:0;height:0}}
#slotPop .popsecs button{{flex:0 0 auto;min-height:34px;padding:5px 13px;border-radius:999px;font-size:14px;font-weight:800;margin:0;cursor:pointer;background:#fff;color:var(--dark,#333876);border:1.5px solid var(--c2,#e7def1);white-space:nowrap}}
#slotPop .popsecs button.sel{{background:var(--ac,#a98fd8);color:#fff;border-color:transparent;box-shadow:0 4px 12px rgba(34,28,41,.18)}}
#slotPop img{{display:block;margin:12px auto 0;width:100%;height:min(40dvh,calc(94dvh - 360px));max-height:min(40dvh,calc(94dvh - 360px));object-fit:contain;border-radius:16px;background:transparent}}
#slotPop .noimg{{margin-top:12px;padding:36px 0;color:var(--muted,#8b91a1);font-size:19px;background:var(--c1,#f1edf6);border-radius:16px}}
#slotPop .qa{{margin-top:14px;text-align:left}}
#slotPop .popnav{{position:sticky;bottom:-1px;display:flex;align-items:center;justify-content:space-between;gap:10px;margin-top:14px;padding:10px 2px 2px;background:#fff}}
#slotPop .popnav button{{min-height:46px;padding:8px 20px;border-radius:999px;font-size:17px;font-weight:800;margin:0;flex:1;max-width:220px;cursor:pointer}}
#slotPop .popnav button:disabled{{opacity:.35;cursor:default}}
#slotPop .popcount{{color:var(--muted,#8b91a1);font-size:15px;font-weight:800;white-space:nowrap}}
#slotPop .x{{position:absolute;top:12px;right:12px;width:44px;height:44px;padding:0;margin:0;border-radius:50%;font-size:22px;line-height:1;cursor:pointer}}
body.proj-big #slotPop img{{height:min(34dvh,calc(94dvh - 430px));max-height:min(34dvh,calc(94dvh - 430px))}}
@media(max-width:640px){{#slotPop{{padding:10px}}#slotPop .box{{padding:16px 14px 12px;border-radius:20px}}#slotPop img{{height:min(36dvh,calc(94dvh - 380px));max-height:min(36dvh,calc(94dvh - 380px))}}#slotPop .popnav{{gap:8px}}#slotPop .popnav button{{min-height:44px;padding:7px 10px;font-size:16px}}#slotPop .x{{top:10px;right:10px;width:42px;height:42px;font-size:20px}}}}
#slotPop .popsecs{{width:fit-content;max-width:100%;margin-left:auto;margin-right:auto;justify-content:flex-start}}
#slotPop .badge2{{max-width:calc(100% - 58px);box-sizing:border-box}}
.actpop-start{{margin:2px 0 12px;min-height:44px;padding:9px 20px;border-radius:999px;font-size:16px;cursor:pointer}}
#slotPop .actpop-card{{display:none;margin-top:14px;padding:38px 20px 34px;border-radius:20px;background:linear-gradient(150deg,var(--c1,#f1edf6),#fff 72%);border:1px solid var(--c2,#e7def1);box-sizing:border-box}}
#slotPop .actpop-kicker{{display:inline-block;background:var(--accent,#7c5cbf);color:#fff;border-radius:999px;padding:6px 20px;font-size:17px;font-weight:900}}
#slotPop .actpop-title{{font-size:clamp(46px,9vw,68px);font-weight:900;color:var(--dark,#333876);line-height:1.25;margin-top:24px;overflow-wrap:anywhere}}
#slotPop .actpop-formula{{font-size:clamp(24px,4.2vw,34px);font-weight:900;color:var(--dark,#333876);line-height:1.45;margin-top:18px;padding-bottom:20px;border-bottom:2px dashed var(--c2,#e7def1);overflow-wrap:anywhere;white-space:pre-wrap}}
#slotPop .actpop-sub{{font-size:clamp(17px,2.8vw,22px);font-weight:800;color:var(--sub,#6b6f79);line-height:1.5;margin-top:10px;overflow-wrap:anywhere}}
#slotPop .actpop-hint{{font-size:16px;color:var(--muted,#8b91a1);margin-top:22px}}
#slotPop .actpop-ex{{text-align:center;margin-top:22px}}
#slotPop .actpop-ex .g{{font-size:clamp(30px,5.4vw,44px);font-weight:900;color:var(--dark,#333876);line-height:1.55;overflow-wrap:anywhere;white-space:pre-wrap}}
#slotPop .actpop-ex .z{{font-size:clamp(20px,3.2vw,26px);color:#6b6f79;line-height:1.6;margin-top:12px;overflow-wrap:anywhere;white-space:pre-wrap}}
body.proj-big #slotPop .actpop-title{{font-size:clamp(56px,10vw,82px)}}
body.proj-big #slotPop .actpop-formula{{font-size:clamp(30px,5vw,42px)}}
body.proj-big #slotPop .actpop-ex .g{{font-size:clamp(38px,6.4vw,56px)}}
body.proj-big #slotPop .actpop-ex .z{{font-size:30px}}
@media(max-width:640px){{#slotPop .actpop-card{{padding:28px 14px 26px}}#slotPop .actpop-title{{font-size:48px}}#slotPop .actpop-formula{{font-size:25px}}.actpop-start{{width:100%;font-size:15px;padding:9px 10px}}}}
@media(max-width:640px){{#dlgPop{{padding:10px}}#dlgPop .box{{padding:20px 16px 14px;border-radius:20px}}#dlgPop .g{{font-size:30px}}#dlgPop .z{{font-size:20px}}#dlgPop .popnav{{gap:8px}}#dlgPop .popnav button{{min-height:46px;padding:7px 10px;font-size:16px}}#dlgPop .x{{top:10px;right:10px;width:42px;height:42px;font-size:20px}}}}
/* 2026-12-26 手機排版修正：分頁單列滑動、五站地圖不裁切 */
nav{{flex-wrap:nowrap!important;overflow-x:auto!important;overflow-y:hidden!important;scrollbar-width:none;-webkit-overflow-scrolling:touch;box-sizing:border-box;max-width:100%}}
nav::-webkit-scrollbar{{display:none}}
nav a,nav button.proj-btn{{flex:0 0 auto!important;white-space:nowrap}}
nav.mnav,nav.pill{{border-radius:26px!important}}
/* 2026-12-26 分頁列美化：統一小膠囊、單列滑動、右緣淡出提示 */
nav{{gap:6px!important;align-items:center!important;scroll-padding:8px}}
nav.mnav,nav.pill{{padding:7px 8px!important;border-radius:999px!important;background:rgba(255,255,255,.88)!important;border:1px solid rgba(166,172,187,.28)!important;box-shadow:0 4px 16px rgba(93,100,117,.08)}}
nav a,nav button.proj-btn{{display:inline-flex!important;align-items:center!important;justify-content:center!important;flex:0 0 auto!important;height:36px!important;min-height:36px!important;padding:0 13px!important;margin:0!important;box-sizing:border-box!important;border-radius:999px!important;border:1.5px solid rgba(166,172,187,.35)!important;background:rgba(255,255,255,.78)!important;color:var(--dark,#333876)!important;font-size:14px!important;font-weight:700!important;line-height:1!important;white-space:nowrap!important;text-decoration:none!important;box-shadow:none!important}}
nav a.home{{background:var(--c1,#f1edf6)!important;color:var(--dark,#333876)!important}}
nav a:hover,nav button.proj-btn:hover{{background:#fff!important;filter:none!important}}
nav a.tab-on,nav button.proj-btn.on{{background:var(--accent,#7c5cbf)!important;color:#fff!important;border-color:var(--accent,#7c5cbf)!important;font-weight:800!important}}
nav.nav-scrollable:not(.nav-end){{-webkit-mask-image:linear-gradient(90deg,#000 calc(100% - 30px),transparent);mask-image:linear-gradient(90deg,#000 calc(100% - 30px),transparent)}}
@media(max-width:640px){{nav a,nav button.proj-btn{{height:34px!important;min-height:34px!important;padding:0 11px!important;font-size:13.5px!important}}}}
.journey{{box-sizing:border-box;max-width:100%;overflow:hidden}}
.journey h2,.journey .hint{{text-wrap:balance}}
.journey-track{{grid-template-columns:repeat(5,minmax(0,1fr))!important;gap:4px}}
.journey-track::before{{top:calc(clamp(42px,13vw,54px)/2 - 3px)}}
.station-btn{{min-width:0;width:100%;padding:0!important}}
.station-dot{{width:clamp(42px,13vw,54px);height:clamp(42px,13vw,54px);flex:none;box-sizing:border-box;display:flex!important;align-items:center!important;justify-content:center!important;padding:0!important;line-height:1!important;text-align:center}}
.station-emoji{{display:flex;align-items:center;justify-content:center;width:1em;height:1em;line-height:1;text-align:center;transform:translateY(-.03em)}}
.station-name{{min-width:0;overflow-wrap:break-word;word-break:normal;text-wrap:balance;padding:0 1px}}
.station-unit,.station-progress{{width:100%;text-align:center;font-size:11.5px;letter-spacing:0}}
.station-stamp{{right:2px;top:-6px}}
@media(max-width:640px){{.journey{{padding:16px 8px 12px}}.station-name{{font-size:clamp(11.5px,3.4vw,13.5px)}}.station-unit,.station-progress{{font-size:11px}}}}
/* 2026-12-26 綜合活動主頁清爽整理：小說明、等寬膠囊、緊湊卡片 */
#act{{padding:18px 18px 20px}}
#act .sec-head{{margin:0 0 2px}}
#act .act-intro{{font-size:13px;line-height:1.55;color:var(--dim,#55657c);margin:2px 0 10px}}
#act .actpop-start{{display:flex;align-items:center;justify-content:center;width:100%;min-height:38px;margin:0 0 10px;padding:7px 14px;border-radius:999px;font-size:14.5px;font-weight:800;line-height:1.25;box-shadow:0 3px 10px rgba(93,100,117,.12)}}
#act .patbtns{{display:grid;grid-template-columns:repeat(auto-fit,minmax(0,1fr));gap:7px;margin:0 0 12px}}
#act .patbtns button{{height:38px;min-height:38px;margin:0;padding:0 8px;font-size:15px;line-height:1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
#act #patterns .task-head{{display:flex;flex-wrap:nowrap;align-items:center;gap:8px;margin:0 0 8px}}
#act .pathead{{flex:1 1 auto;min-width:0;margin:0;font-size:clamp(19px,4.6vw,24px);line-height:1.35;overflow-wrap:anywhere}}
#act #patterns .task-btns{{flex:0 0 auto;display:flex;flex-wrap:nowrap;align-items:center;gap:5px;margin-left:auto}}
#act #patterns .task-btns button{{height:30px;min-height:30px;margin:0;padding:0 9px;font-size:12px;font-weight:600;line-height:1;white-space:nowrap;color:var(--dim,#55657c);background:rgba(255,255,255,.6);border:1px solid var(--line,#e3dee9);box-shadow:none}}
#act .patmsg{{font-size:11.5px;line-height:1.4;color:var(--dim,#55657c);text-align:right;margin:-2px 0 5px}}
#act .patmsg:empty{{display:none}}
#act .patex{{padding:12px 14px;margin:0 0 8px;border-radius:15px}}
#act .patex .g{{font-size:clamp(22px,5vw,29px);line-height:1.4}}
#act .patex .z{{font-size:16.5px;line-height:1.45;margin-top:3px}}
#act #slotBtns{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px;margin:16px 0 10px;padding-top:14px;border-top:1px solid var(--line,#e3dee9)}}
#act #slotBtns button{{height:38px;min-height:38px;margin:0;padding:0 6px;font-size:14.5px;line-height:1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
#act .slothead{{font-size:22px;line-height:1.35;margin:0 0 2px}}
#act .slotdesc{{font-size:15.5px;line-height:1.55;color:var(--dim,#55657c);margin:0 0 10px}}
#act .slotwrap{{gap:10px}}
#act .slotimg{{border-radius:14px}}
#act .imgtools{{display:flex;flex-wrap:wrap;align-items:center;gap:7px;margin-top:8px}}
#act .imgbtn{{height:32px;min-height:32px;padding:0 11px;font-size:12.5px;font-weight:600;line-height:1;color:var(--dim,#55657c);background:rgba(255,255,255,.6);border:1px solid var(--line,#e3dee9);box-shadow:none}}
#act .qnav{{display:flex;flex-wrap:nowrap;align-items:center;gap:5px;margin-left:auto}}
#act .qnav button{{height:34px;min-height:34px;margin:0;padding:0 10px;font-size:13.5px;line-height:1;white-space:nowrap}}
#act .qnav .qnum{{flex:0 0 34px;width:34px;padding:0}}
#act .qhead{{display:flex;flex-wrap:nowrap;align-items:center;gap:8px;margin:0}}
#act .qcount{{font-size:16px;line-height:1.35;margin:0;white-space:nowrap}}
#act .qtools{{display:flex;flex-wrap:nowrap;gap:5px;margin-left:auto}}
#act .qtools button{{height:30px;min-height:30px;margin:0;padding:0 9px;font-size:12px;font-weight:600;line-height:1;white-space:nowrap;color:var(--dim,#55657c);background:rgba(255,255,255,.6);border:1px solid var(--line,#e3dee9);box-shadow:none}}
#act .qa{{padding:14px 15px;border-radius:15px}}
#act .qa .q .g{{font-size:clamp(23px,5.2vw,31px);line-height:1.45}}
#act .qa .q .z{{font-size:16px;line-height:1.5;margin-top:3px}}
#act .qa .a{{margin-top:10px}}
#act .qa .a .g{{font-size:clamp(21px,4.6vw,28px);line-height:1.45}}
#act .qa .a .z{{font-size:15.5px;line-height:1.5;margin-top:3px}}
#act .qa>button{{height:34px;min-height:34px;margin:10px 0 0;padding:0 14px;font-size:14px;line-height:1}}
#act .ordedit{{padding:12px;border-radius:14px;margin:8px 0}}
#act .ordedit label{{font-size:14px;margin:7px 0 3px}}
#act .ordedit input[type=text]{{padding:7px 9px;font-size:15px}}
@media(max-width:640px){{#act{{padding:15px 13px 17px}}#act .patbtns button{{font-size:14px}}#act #slotBtns button{{font-size:13.5px}}#act .pathead{{font-size:19px}}#act #patterns .task-btns button{{padding:0 7px}}#act .qnav{{margin-left:0}}#act .imgtools{{justify-content:space-between}}}}
/* 2026-12-26 填滿按鈕改輕盈粉嫩漸層＋句型四鈕同一列 */
nav a.tab-on,nav button.proj-btn.on,button.sel,.chips button.sel,#slotPop .popsecs button.sel,.station-tab.active,.opt.sel{{background:linear-gradient(135deg,#fff 0%,color-mix(in srgb,var(--accent,#7c5cbf) 20%,#fff) 52%,color-mix(in srgb,var(--accent,#7c5cbf) 36%,#fff) 100%)!important;color:var(--dark,#333876)!important;border-color:color-mix(in srgb,var(--accent,#7c5cbf) 52%,#fff)!important;font-weight:800!important;box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--accent,#7c5cbf) 30%,#fff),0 3px 10px rgba(93,100,117,.10)!important}}
.station-tab.active{{background:linear-gradient(135deg,#fff 0%,var(--sc-soft,#f1edf6) 52%,color-mix(in srgb,var(--sc,#a98fd8) 34%,#fff) 100%)!important;border-color:color-mix(in srgb,var(--sc,#a98fd8) 58%,#fff)!important}}
button.primary{{background:linear-gradient(135deg,#fff 0%,color-mix(in srgb,var(--accent,#7c5cbf) 28%,#fff) 52%,color-mix(in srgb,var(--accent,#7c5cbf) 46%,#fff) 100%)!important;color:var(--dark,#333876)!important;border-color:color-mix(in srgb,var(--accent,#7c5cbf) 58%,#fff)!important;font-weight:800!important;box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--accent,#7c5cbf) 34%,#fff),0 3px 10px rgba(93,100,117,.12)!important}}
button.primary:hover{{filter:none!important;background:linear-gradient(135deg,#fff 0%,color-mix(in srgb,var(--accent,#7c5cbf) 34%,#fff) 52%,color-mix(in srgb,var(--accent,#7c5cbf) 54%,#fff) 100%)!important}}
nav a.home{{background:linear-gradient(135deg,#fff,var(--c1,#f1edf6))!important;color:var(--dark,#333876)!important;border-color:color-mix(in srgb,var(--accent,#7c5cbf) 42%,#fff)!important}}
#slotPop .actpop-kicker{{background:linear-gradient(135deg,color-mix(in srgb,var(--accent,#7c5cbf) 30%,#fff),color-mix(in srgb,var(--accent,#7c5cbf) 48%,#fff))!important;color:var(--dark,#333876)!important;border:1px solid color-mix(in srgb,var(--accent,#7c5cbf) 45%,#fff)}}
#dlgPop .rolepill{{background:linear-gradient(135deg,#fff,color-mix(in srgb,var(--accent,#7c5cbf) 26%,#fff))!important;color:#333876!important;border:1px solid color-mix(in srgb,var(--accent,#7c5cbf) 45%,#fff)}}
.mbtn,.mbtn.station{{background:linear-gradient(135deg,#fff,color-mix(in srgb,var(--sc,#7c5cbf) 30%,#fff) 55%,color-mix(in srgb,var(--sc,#7c5cbf) 48%,#fff))!important;color:var(--dark,#333876)!important;border:1px solid color-mix(in srgb,var(--sc,#7c5cbf) 52%,#fff)!important;box-shadow:0 3px 10px rgba(93,100,117,.12)!important}}
.mbtn:hover,.mbtn.station:hover{{background:linear-gradient(135deg,#fff,color-mix(in srgb,var(--sc,#7c5cbf) 38%,#fff) 55%,color-mix(in srgb,var(--sc,#7c5cbf) 58%,#fff))!important}}
.card-type,.discuss-tag,.culture-explain-chevron,.room-badge{{background:linear-gradient(135deg,#fff,color-mix(in srgb,var(--sc,#7c5cbf) 26%,#fff) 60%,color-mix(in srgb,var(--sc,#7c5cbf) 42%,#fff))!important;color:var(--dark,#333876)!important;border:1px solid color-mix(in srgb,var(--sc,#7c5cbf) 45%,#fff)}}
.station-btn.active .station-dot{{background:linear-gradient(135deg,#fff,var(--sc-soft,#f1edf6) 55%,color-mix(in srgb,var(--sc,#a98fd8) 38%,#fff))!important}}
.portal-back{{background:linear-gradient(135deg,#fff,color-mix(in srgb,var(--accent,#7c5cbf) 26%,#fff) 60%,color-mix(in srgb,var(--accent,#7c5cbf) 42%,#fff))!important;color:var(--dark,#333876)!important;border:1px solid color-mix(in srgb,var(--accent,#7c5cbf) 48%,#fff);box-shadow:0 3px 10px rgba(93,100,117,.10)!important}}
#act .patbtns{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px;margin:0 0 12px}}
#act .patbtns button{{height:38px;min-height:38px;margin:0;padding:0 5px;font-size:13.5px;line-height:1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
#act .patbtns button.pat-tool{{font-size:12.5px;font-weight:600;color:var(--dim,#55657c);background:rgba(255,255,255,.62);border:1px solid var(--line,#e3dee9);box-shadow:none}}
#act .patbtns button.pat-tool:hover{{background:#fff;color:var(--dark,#333876)}}
@media(max-width:640px){{#act .patbtns{{gap:5px}}#act .patbtns button{{font-size:12.5px;padding:0 3px}}#act .patbtns button.pat-tool{{font-size:12px}}}}

/* 2026-12-26 清爽整理：黃綠藍紫主色、粉只作小點綴，淺漸層取代重實色填充 */
.imgbtn{{background:linear-gradient(135deg,#fff,color-mix(in srgb,var(--accent,#7c5cbf) 22%,#fff) 55%,color-mix(in srgb,var(--accent,#7c5cbf) 40%,#fff))!important;color:var(--dark,#333876)!important;border:1px solid color-mix(in srgb,var(--accent,#7c5cbf) 48%,#fff)!important;box-shadow:0 3px 10px rgba(93,100,117,.10)!important}}
.station-stamp{{background:linear-gradient(135deg,#fff,color-mix(in srgb,var(--sc,#a98fd8) 34%,#fff))!important;color:var(--dark,#333876)!important;border:1px solid color-mix(in srgb,var(--sc,#a98fd8) 52%,#fff);box-shadow:0 3px 8px rgba(93,100,117,.14)!important}}
.role-tag{{color:#4c5261!important;border:1px solid rgba(255,255,255,.85);box-shadow:inset 0 0 0 1px rgba(93,100,117,.14)}}
.cat-box h3 .from,.cat-box .from{{background:linear-gradient(135deg,#fff,color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 26%,#fff) 60%,color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 42%,#fff))!important;color:#333876!important;border:1px solid color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 45%,#fff)}}
.task-card::before{{background:linear-gradient(90deg,color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 35%,#fff),color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 60%,#fff))!important}}
.journey-track::before{{background:linear-gradient(90deg,color-mix(in srgb,var(--accent,#7c5cbf) 30%,#fff),color-mix(in srgb,var(--accent,#7c5cbf) 55%,#fff))!important}}
.journey-track::before{{opacity:.8}}
.mhero h1{{background:linear-gradient(92deg,#333876,var(--accent,#7c5cbf))!important;-webkit-background-clip:text!important;background-clip:text!important;color:transparent!important}}
.task-card{{border:2px solid color-mix(in srgb,var(--sc,#a98fd8) 46%,#fff)!important;box-shadow:0 10px 28px rgba(93,100,117,.12)!important}}
.culture-card{{border-top:6px solid color-mix(in srgb,var(--sc,#a98fd8) 52%,#fff)!important;box-shadow:0 8px 24px rgba(93,100,117,.10)!important}}
.station-tab{{border-color:color-mix(in srgb,var(--sc,#a98fd8) 52%,#fff)!important}}
.station-dot{{border-color:color-mix(in srgb,var(--sc,#a98fd8) 56%,#fff)!important;background:linear-gradient(135deg,#fff,var(--sc-soft,#f1edf6))!important;box-shadow:0 4px 12px rgba(93,100,117,.12)!important}}
.done-badge{{border-color:color-mix(in srgb,var(--sc,#a98fd8) 58%,#fff)!important;color:var(--dark,#333876)!important;background:linear-gradient(135deg,rgba(255,255,255,.92),var(--sc-soft,#f1edf6))!important}}
.card-chip.current{{background:linear-gradient(135deg,#fff,var(--sc-soft,#f1edf6))!important;border-color:color-mix(in srgb,var(--sc,#a98fd8) 56%,#fff)!important}}
.discuss-box{{border-color:color-mix(in srgb,var(--sc,#a98fd8) 52%,#fff)!important}}
.journey,.culture-explain,.howto,.cat-box{{box-shadow:0 8px 24px rgba(93,100,117,.10)!important}}
/* 按鈕統一：膠囊、等高、置中（詞彙拖曳鈕/站點/關閉鈕/摺疊鈕維持原樣） */
button:not(.tok):not(.station-btn):not(.x):not(.culture-explain-toggle){{display:inline-flex;align-items:center;justify-content:center;gap:6px;line-height:1.25}}
.chips{{display:flex;flex-wrap:wrap;gap:7px;align-items:center}}
.chips button{{margin:0;min-height:38px;padding:7px 16px}}
.opt,.card-chip{{display:inline-flex;align-items:center;justify-content:center;min-height:36px;padding:6px 15px;line-height:1.25}}
.mbtn{{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:10px 24px;line-height:1.25}}
.imgbtn{{display:inline-flex;align-items:center;justify-content:center;min-height:38px;padding:8px 18px;font-size:15px;line-height:1.25}}
#act .imgbtn{{min-height:32px}}
button:focus-visible,a:focus-visible,.imgbtn:focus-visible{{outline:2px solid color-mix(in srgb,var(--accent,#7c5cbf) 55%,#fff);outline-offset:2px}}
/* 卡片與間距統一 */
.card{{border-radius:18px;padding:12px 10px 11px;box-shadow:0 4px 16px rgba(93,100,117,.07)}}
.grid{{gap:12px}}
.qa,.patex{{border-radius:18px}}
.sent,.line,.script-line{{border-radius:14px}}
.cat,.cat-box,.culture-card{{border-radius:18px}}
.sec-head{{gap:8px 12px;margin-bottom:10px}}
section{{margin-top:34px}}
.mwrap section.block{{margin-top:34px}}
.card-chips{{gap:7px}}
@media(max-width:640px){{section{{margin-top:26px}}.mwrap section.block{{margin-top:26px}}.chips{{gap:6px}}.chips button{{min-height:36px;padding:6px 13px}}.mbtn{{min-height:42px;padding:9px 20px}}}}


/* ===== 2026-12-26 總入口截圖色票（第7-10冊28頁）：一課一色系 =====
   每課只用一個色系（薄荷/天藍/薰衣草/奶油/蜜桃，依單元輪替）的深淺漸層，
   不再逐詞逐卡彩虹輪色；文字深藍/石板灰、圖示跟本課色系、不用粉紅點綴；選中底線、
   關閉鈕、焦點框用本課色系，完成章與站選中底線用該站色系。對話說話者＝同色系深淺五階。
   綜合任務每站用該單元色系（--sc），站內同色。版面/等高規則不變。 */
:root{{--navy:#333876;--slate:#55657c;--icon:color-mix(in srgb,var(--accent,#7c5cbf) 76%,#333876);--accentline:var(--accent,#7c5cbf);--accentsoft2:color-mix(in srgb,var(--accent,#7c5cbf) 16%,#fff);--gink:#333876;
--u1:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 10%,#fff) 55%,color-mix(in srgb,var(--accent,#7c5cbf) 18%,#fff));
--u2:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 18%,#fff) 55%,color-mix(in srgb,var(--accent,#7c5cbf) 30%,#fff));
--u3:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 28%,#fff) 55%,color-mix(in srgb,var(--accent,#7c5cbf) 44%,#fff));
--ub:color-mix(in srgb,var(--accent,#7c5cbf) 45%,#fff);
--ub2:color-mix(in srgb,var(--accent,#7c5cbf) 62%,#fff)}}
/* 圖示/衍生色一律跟目前課/站色系重算：body 層定義，綜合任務切站改 --accent 即整頁跟色，不再固定薰衣草紫撞薄荷綠（反之亦然） */
body{{--icon:color-mix(in srgb,var(--accent,#7c5cbf) 76%,#333876);--accentline:var(--accent,#7c5cbf);--accentsoft2:color-mix(in srgb,var(--accent,#7c5cbf) 16%,#fff);--u1:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 10%,#fff) 55%,color-mix(in srgb,var(--accent,#7c5cbf) 18%,#fff));--u2:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 18%,#fff) 55%,color-mix(in srgb,var(--accent,#7c5cbf) 30%,#fff));--u3:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 28%,#fff) 55%,color-mix(in srgb,var(--accent,#7c5cbf) 44%,#fff));--ub:color-mix(in srgb,var(--accent,#7c5cbf) 45%,#fff);--ub2:color-mix(in srgb,var(--accent,#7c5cbf) 62%,#fff)}}
body.mission,body:has(>main.mwrap){{--ac:var(--accent);--c2:color-mix(in srgb,var(--accent) 38%,#fff);--line:color-mix(in srgb,var(--accent) 45%,#fff);--border:color-mix(in srgb,var(--accent) 45%,#fff);--lav:var(--c2);--lavsoft:var(--c1);--mint:var(--accent);--mintsoft:var(--c1);--butter:var(--c2);--buttersoft:var(--c1);--accentmid:var(--c2);--accentsoft:var(--c1)}}
body{{background:linear-gradient(160deg,color-mix(in srgb,var(--accent,#7c5cbf) 11%,#fff),#ffffff 55%,color-mix(in srgb,var(--accent,#7c5cbf) 17%,#fff))!important;color:var(--slate)!important}}
h1,h2,h3,.sec-head h2{{color:var(--navy)!important}}
.small,footer,.sec-desc,.dlgpop-hint{{color:#6b7a90!important}}
footer a{{color:var(--icon)!important}}
::selection{{background:var(--accentsoft2)}}
body>a[href*="portal.html"]{{background:var(--u1)!important;border:1px solid var(--ub)!important;color:var(--navy)!important;box-shadow:inset 3px 0 0 var(--accentline),0 3px 10px rgba(85,101,124,.10)!important}}
a:focus-visible,button:focus-visible,.imgbtn:focus-visible,input:focus-visible,select:focus-visible,textarea:focus-visible{{outline:2px solid var(--accentline)!important;outline-offset:2px}}
/* hero 與資訊膠囊：同色系 */
.hero-card{{background:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 8%,#fff) 55%,color-mix(in srgb,var(--accent,#7c5cbf) 16%,#fff))!important;border-color:var(--ub)!important}}
.hero-tag,.mhero .kicker,.badge,.room-badge,.sec-head .en,#pop .badge2,#sentPop .badge2,#vidPop .badge2,#slotPop .badge2,#slotPop .actpop-kicker,.ordmeta .score,#qTitle,.score,.deck-meta .count,.cat-box .from,.cat-box h3 .from{{display:inline-flex!important;align-items:center;justify-content:center;min-height:28px;background:var(--u2)!important;border:1px solid var(--ub)!important;color:var(--navy)!important}}
.room-badge{{min-height:26px}}
.hero-meta{{display:flex;flex-wrap:wrap;gap:8px;align-items:stretch}}
.hero-meta span{{display:inline-flex;align-items:center;justify-content:center;text-align:center;flex:1 1 auto;min-height:34px;padding:5px 14px;line-height:1.35;font-weight:700;background:var(--u2)!important;border:1px solid var(--ub)!important;color:var(--navy)!important}}
@media(max-width:640px){{.hero-meta{{display:grid;grid-template-columns:1fr 1fr}}.hero-meta span{{min-height:36px;padding:5px 6px}}.hero-meta span:last-child{{grid-column:1/-1}}}}
.portal-back,.mwrap .portal-back,body.mission .portal-back{{background:var(--u2)!important;border:1px solid var(--ub2)!important;color:var(--navy)!important;box-shadow:inset 3px 0 0 var(--accentline),0 3px 10px rgba(85,101,124,.10)!important}}
.mhero h1{{background:linear-gradient(92deg,var(--navy),var(--accent,#7c5cbf))!important;-webkit-background-clip:text!important;background-clip:text!important;color:transparent!important}}
.mhero .sub{{color:var(--slate)!important}}
/* 分頁與導覽 */
nav,nav.mnav,nav.pill,body.mission nav.pill{{background:linear-gradient(135deg,rgba(255,255,255,.95),color-mix(in srgb,var(--accent,#7c5cbf) 8%,#fff))!important}}
nav a,nav button.proj-btn,body.mission nav.pill a,.room-pick a{{background:var(--u1)!important;border-color:var(--ub)!important;color:var(--navy)!important}}
nav a.home,nav.mnav a.home,body.mission nav.pill a.home{{background:var(--u2)!important;border-color:var(--ub2)!important;color:var(--navy)!important}}
nav a:hover,nav button.proj-btn:hover,body.mission nav.pill a:hover,.station-tab:hover,button:hover,.btn:hover,.mbtn:hover,.qs-card-btn:hover,.card-chip:hover,.opt:hover{{background:var(--u2)!important;color:var(--navy)!important}}
nav a.tab-on,nav button.proj-btn.on,button.primary,button.sel,.chips button.sel,.opt.sel,.card-chip.current,#slotPop .popsecs button.sel,.actpop-start,.slotpop-ansbtn,.culture-explain-chevron,.room-pick a.on{{background:var(--u3)!important;border:1px solid var(--ub2)!important;color:var(--navy)!important;font-weight:800!important;box-shadow:inset 0 -3px 0 var(--accentline),0 3px 10px rgba(85,101,124,.12)!important}}
.station-tab{{background:linear-gradient(135deg,#fff,var(--sc-soft,#efe9fb))!important;border-color:color-mix(in srgb,var(--sc,#7c5cbf) 52%,#fff)!important;color:var(--navy)!important}}
.station-tab.active{{background:linear-gradient(135deg,#fff,var(--sc-soft,#efe9fb) 45%,color-mix(in srgb,var(--sc,#7c5cbf) 42%,#fff))!important;color:var(--navy)!important;box-shadow:inset 0 -3px 0 var(--sc,#7c5cbf),0 3px 10px rgba(85,101,124,.12)!important}}
/* 按鈕：一般淺漸層、主要/選中較深、編輯鈕低調、圖示紫 */
button,.btn,.mbtn,.qs-card-btn,.card-chip,.opt,.icon-btn,.room-name-btn,.chips button,#slotPop .popsecs button{{background:var(--u1)!important;border:1px solid var(--ub)!important;color:var(--navy)!important}}
.mbtn,.btn{{min-height:44px}}
.mbtn.ghost,.btn.ghost,.mbtn.danger,.btn.danger{{background:linear-gradient(135deg,#fff,color-mix(in srgb,var(--accent,#7c5cbf) 6%,#fff))!important;border:1px solid var(--ub)!important;color:var(--slate)!important;box-shadow:none!important}}
.task-btns button:not(.primary),.qtools button,#act .qtools button,#act #patterns .task-btns button,#pop .exhead button,.ordedit button,#catEdit button,.vocrow button,.ordtok button,.meditor button,.editor button,#deckTools button,#act .patbtns button.pat-tool{{background:linear-gradient(135deg,rgba(255,255,255,.85),color-mix(in srgb,var(--accent,#7c5cbf) 7%,#fff))!important;border:1px solid var(--ub)!important;color:var(--slate)!important;box-shadow:none!important}}
.imgbtn,#act .imgbtn{{background:var(--u2)!important;border:1px solid var(--ub)!important;color:var(--icon)!important}}
.icon-btn{{color:var(--icon)!important}}
.culture-explain-chevron{{color:var(--icon)!important}}
.chips button,.opt,.card-chip{{display:inline-flex;align-items:center;justify-content:center;min-height:38px;line-height:1.25}}
.opt-row,.card-chips,.chips{{align-items:center}}
.deck-actions button{{min-height:44px}}
.qnav button,.qtools button,.patbtns button,#slotBtns button{{box-sizing:border-box}}
button.x,#pop .x,#sentPop .x,#vidPop .x,#dlgPop .x,#slotPop .x{{background:linear-gradient(135deg,#fff,var(--accentsoft2))!important;border:1px solid var(--ub2)!important;color:var(--icon)!important}}
.card-chip.done::after{{color:var(--icon)!important}}
/* 課文色框與語序膠囊：同色系深淺，不輪色 */
span.tok,button.tok{{background:var(--u2)!important;border:1px solid var(--ub)!important;color:var(--navy)!important}}
span.tok:hover,span.tok:active,button.tok:hover{{box-shadow:inset 0 -3px 0 var(--accentline),0 3px 10px rgba(85,101,124,.14)!important}}
.sent .g .tok,#sentPop .g .tok,#vidPop .g .tok{{display:inline-flex;align-items:center;justify-content:center;box-sizing:border-box}}
#ansBox button.tok{{background:var(--u3)!important;border-color:var(--ub2)!important;box-shadow:inset 0 -3px 0 rgba(85,101,124,.18),0 3px 10px rgba(85,101,124,.10)!important}}
button.tok.right{{background:linear-gradient(135deg,color-mix(in srgb,var(--accent,#7c5cbf) 30%,#fff),color-mix(in srgb,var(--accent,#7c5cbf) 48%,#fff))!important;border-color:var(--ub2)!important;color:var(--navy)!important;box-shadow:inset 0 0 0 1.5px var(--accent,#7c5cbf)!important}}
button.tok.wrong{{background:#fff!important;border:1.5px dashed #aeb8c6!important;color:#8a97a8!important;text-decoration:line-through}}
.ansbox{{background:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 10%,#fff))!important;border-color:var(--ub)!important}}
.ansbox.dragover{{background:var(--u2)!important}}
.ordtok,.vocrow{{background:var(--u1)!important;border:1px solid var(--ub)!important}}
/* 卡片與內容框 */
.sent{{background:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 9%,#fff))!important;border:1px solid var(--ub)!important}}
.sent .g{{color:var(--navy)!important}}.sent .z{{color:var(--slate)!important}}
.card{{height:100%;box-sizing:border-box;background:linear-gradient(160deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 12%,#fff))!important;border:1px solid var(--ub)!important}}
.card .w{{color:var(--navy)!important}}
.card img,.card .noimg,#pop .noimg,#slotPop .noimg,.vph,.vwrap{{background:linear-gradient(150deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 14%,#fff))!important;color:var(--slate)!important}}
.qa,.patex,.cat,.details,details,.ordedit,.empty,.meditor,.editor,.edit-card,.script-box,.room-name-box,#pop .ex{{background:linear-gradient(140deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 10%,#fff))!important;border:1px solid var(--ub)!important;color:var(--slate)!important}}
.qa .g,.patex .g,#pop .ex .g,#pop .word{{color:var(--navy)!important}}
.qa .z,.patex .z,#pop .ex .z{{color:var(--slate)!important}}
#pop .ex .lab{{color:var(--icon)!important}}
input[type=text],input:not([type]),textarea,select,.mfield input,.mfield textarea,.mfield select,.field input,.field textarea,.field select,#catEdit input,.sent input,.ordedit input[type=text],#pop .exedit input[type=text],.room-name-box input,.script-line select,.line input,.script-line input{{background:linear-gradient(180deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 5%,#fff))!important;color:var(--navy)!important;border-color:var(--ub)!important}}
.toggle-row input{{accent-color:var(--icon)!important}}
/* 對話說話者：同色系深淺五階，主講者 r0 淺 / r1 深，r3/r4 虛線邊再分 */
.line .g,.script-line .g{{color:var(--navy)!important}}
.line .z,.line .t,.script-line .t{{color:var(--slate)!important}}
.line.r0{{background:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 8%,#fff))!important;border-left:4px solid color-mix(in srgb,var(--accent,#7c5cbf) 45%,#fff)!important}}
.line.r0 .role{{background:linear-gradient(135deg,#fff,color-mix(in srgb,var(--accent,#7c5cbf) 20%,#fff))!important;border:1px solid var(--ub);color:var(--navy)!important}}
.line.r1{{background:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 22%,#fff))!important;border-left:4px solid var(--accent,#7c5cbf)!important}}
.line.r1 .role{{background:linear-gradient(135deg,color-mix(in srgb,var(--accent,#7c5cbf) 42%,#fff),color-mix(in srgb,var(--accent,#7c5cbf) 58%,#fff))!important;border:1px solid var(--ub2);color:var(--navy)!important}}
.line.r2{{background:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 32%,#fff))!important;border-left:4px solid color-mix(in srgb,var(--accent,#7c5cbf) 80%,#333876)!important}}
.line.r2 .role{{background:linear-gradient(135deg,color-mix(in srgb,var(--accent,#7c5cbf) 62%,#fff),var(--accent,#7c5cbf))!important;border:1px solid var(--ub2);color:#fff!important}}
.line.r3{{background:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 15%,#fff))!important;border-left:4px dashed color-mix(in srgb,var(--accent,#7c5cbf) 65%,#fff)!important}}
.line.r3 .role{{background:linear-gradient(135deg,#fff,color-mix(in srgb,var(--accent,#7c5cbf) 32%,#fff))!important;border:1px dashed var(--ub2);color:var(--navy)!important}}
.line.r4{{background:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 27%,#fff))!important;border-left:4px dashed var(--accent,#7c5cbf)!important}}
.line.r4 .role{{background:linear-gradient(135deg,color-mix(in srgb,var(--accent,#7c5cbf) 50%,#fff),color-mix(in srgb,var(--accent,#7c5cbf) 66%,#fff))!important;border:1px dashed var(--ub2);color:var(--navy)!important}}
.role,.role-tag{{display:inline-flex!important;align-items:center;justify-content:center;min-height:28px;box-sizing:border-box}}
.line{{background:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 10%,#fff))!important}}
.role{{background:var(--u2)!important;border:1px solid var(--ub);color:var(--navy)!important}}
.script-line{{background:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 12%,#fff))!important;border-left:4px solid color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 60%,#fff)!important}}
.script-line .role-tag{{background:linear-gradient(135deg,#fff,color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 30%,#fff))!important;border:1px solid color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 50%,#fff)!important;color:var(--navy)!important}}
/* 彈窗 */
#pop .box,#sentPop .box,#vidPop .box,#dlgPop .box,#slotPop .box{{background:linear-gradient(160deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 9%,#fff))!important}}
#dlgPop .box{{border-left:6px solid var(--ub2)!important}}
#dlgPop .rolepill{{background:var(--u3)!important;border:1px solid var(--ub2)!important;color:var(--navy)!important}}
#dlgPop .g{{color:var(--navy)!important}}#dlgPop .z{{color:var(--slate)!important}}
#pop .popnav,#sentPop .popnav,#vidPop .popnav,#dlgPop .popnav,#slotPop .popnav{{background:linear-gradient(180deg,rgba(255,255,255,.55),color-mix(in srgb,var(--accent,#7c5cbf) 10%,#fff))!important}}
#pop .popnav button,#sentPop .popnav button,#vidPop .popnav button,#dlgPop .popnav button,#slotPop .popnav button{{flex:1;max-width:220px}}
#slotPop .actpop-card{{background:linear-gradient(150deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 12%,#fff))!important;border-color:var(--ub)!important}}
#slotPop .actpop-title,#slotPop .actpop-formula,#slotPop .actpop-ex .g{{color:var(--navy)!important}}
#slotPop .actpop-sub,#slotPop .actpop-ex .z{{color:var(--slate)!important}}
/* 綜合任務：站內只用該站單元色系深淺 */
.journey,.discuss-box,.culture-explain,.howto{{background:linear-gradient(150deg,#ffffff,color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 10%,#fff))!important;border:1px solid color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 40%,#fff)!important;color:var(--slate)!important}}
.journey h2,.discuss-box h3,.culture-explain h3,.howto h3{{color:var(--navy)!important}}
.station-dot{{background:linear-gradient(135deg,#fff,var(--sc-soft,#efe9fb) 60%,color-mix(in srgb,var(--sc,#7c5cbf) 30%,#fff))!important;border-color:color-mix(in srgb,var(--sc,#7c5cbf) 58%,#fff)!important}}
.station-btn.active .station-dot{{background:linear-gradient(135deg,#fff,var(--sc-soft,#efe9fb) 35%,color-mix(in srgb,var(--sc,#7c5cbf) 46%,#fff))!important;box-shadow:inset 0 -3px 0 var(--sc,#7c5cbf),0 4px 14px rgba(85,101,124,.16)!important}}
.station-name{{color:var(--navy)!important}}.station-unit,.station-progress{{color:#6b7a90!important}}
.station-stamp{{background:linear-gradient(135deg,#fff,color-mix(in srgb,var(--sc,#7c5cbf) 38%,#fff))!important;border:1px solid color-mix(in srgb,var(--sc,#7c5cbf) 55%,#fff);color:var(--navy)!important}}
.all-stamps{{background:linear-gradient(90deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 22%,#fff))!important;color:var(--navy)!important;border:1px solid var(--ub)!important}}
.deck-zone{{background:linear-gradient(150deg,#ffffff,var(--sc-soft,#efe9fb) 70%)!important;border:1px solid color-mix(in srgb,var(--sc,#7c5cbf) 38%,#fff)!important}}
.task-card{{background:linear-gradient(160deg,#ffffff,var(--sc-soft,#efe9fb) 135%)!important;border:2px solid color-mix(in srgb,var(--sc,#7c5cbf) 48%,#fff)!important;color:var(--slate)!important}}
.task-card h3{{color:var(--navy)!important}}
.task-card .gloss{{background:linear-gradient(140deg,#ffffff,color-mix(in srgb,var(--sc-soft,#efe9fb) 78%,#fff))!important;border:1px solid color-mix(in srgb,var(--sc,#7c5cbf) 32%,#fff)}}
.task-card .gloss .g{{color:var(--navy)!important}}.task-card .gloss .t{{color:var(--slate)!important}}
.task-card::before,.journey-track::before{{background:linear-gradient(90deg,color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 35%,#fff),color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 55%,#fff))!important}}
.card-type,.discuss-tag{{display:inline-flex;align-items:center;justify-content:center;min-height:28px;background:linear-gradient(135deg,#fff,color-mix(in srgb,var(--sc,#7c5cbf) 34%,#fff) 60%,color-mix(in srgb,var(--sc,#7c5cbf) 48%,#fff))!important;border:1px solid color-mix(in srgb,var(--sc,#7c5cbf) 55%,#fff);color:var(--navy)!important}}
.card-type.culture{{background:linear-gradient(135deg,#fff,color-mix(in srgb,var(--sc,#7c5cbf) 34%,#fff))!important;border-color:color-mix(in srgb,var(--sc,#7c5cbf) 52%,#fff)!important;color:var(--icon)!important}}
.done-badge{{background:linear-gradient(135deg,#fff,var(--sc-soft,#efe9fb))!important;border-color:color-mix(in srgb,var(--sc,#7c5cbf) 58%,#fff)!important;color:var(--navy)!important}}
.cat-box{{height:100%;box-sizing:border-box;background:linear-gradient(150deg,#ffffff,color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 12%,#fff))!important;border:1px solid color-mix(in srgb,var(--sc,var(--accent,#7c5cbf)) 45%,#fff)!important;color:var(--slate)!important}}
.cat-box h3{{color:var(--navy)!important}}
.culture-card{{height:100%;box-sizing:border-box;background:linear-gradient(155deg,#ffffff,var(--sc-soft,#efe9fb) 140%)!important;border:1px solid color-mix(in srgb,var(--sc,#7c5cbf) 40%,#fff)!important;border-top:6px solid color-mix(in srgb,var(--sc,#7c5cbf) 52%,#fff)!important;color:var(--slate)!important}}
.culture-card h3{{color:var(--navy)!important}}
.culture-card .qs{{background:linear-gradient(140deg,#ffffff,color-mix(in srgb,var(--sc-soft,#efe9fb) 80%,#fff))!important;border:1px solid color-mix(in srgb,var(--sc,#7c5cbf) 30%,#fff)}}
body:has(>main.mwrap){{background:linear-gradient(160deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 10%,#fff))!important;background-attachment:fixed}}
/* 入口頁：每張單元卡＝該單元色系（.u1-.u5 於 portal 內依冊設定），數字/箭頭紫 */
.pcard{{min-height:150px;color:var(--slate)!important}}
.pcard h2{{color:var(--navy)!important}}.pcard p{{color:var(--slate)!important}}
.pcard b{{color:var(--pc,var(--icon))!important}}
.pcard .num{{background:linear-gradient(160deg,rgba(255,255,255,.72),rgba(255,255,255,.28))!important}}
.pcard .digit{{color:var(--pc,var(--icon))!important}}
.pcard.u6{{background:linear-gradient(120deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 18%,#fff) 48%,color-mix(in srgb,var(--accent,#7c5cbf) 38%,#fff))!important}}
.phead h1{{color:var(--navy)!important}}.phead h1 .book-name{{color:var(--icon)!important}}
.phead .subtitle{{color:var(--slate)!important}}
@media(max-width:640px){{.pcard{{min-height:132px}}.hero-meta span{{min-height:36px}}}}
/* 2026-12-26 圖片填滿統一（第7-10冊）：裝飾 hero 用 cover 填滿統一 1100/523 框、無左右留白；
   老師上傳手語圖用 contain 不裁主體，框統一比例且底色配圖的白底，留白與圖融為一體不露邊 */
.hero img,.hero-img,.mhero .hero-img,.phead .hero-img{{display:block;width:100%!important;height:auto!important;aspect-ratio:1100/523!important;object-fit:cover!important;object-position:center!important;box-sizing:border-box}}
.card img{{display:block;width:100%!important;height:auto!important;aspect-ratio:1/1!important;object-fit:contain!important;object-position:center!important;background:#fff!important;box-sizing:border-box}}
.card .noimg{{aspect-ratio:1/1!important;box-sizing:border-box}}
.slotimg{{display:block;width:100%!important;height:auto!important;max-height:none!important;aspect-ratio:1/1!important;object-fit:contain!important;object-position:center!important;background:#fff!important;border:1px solid var(--line,#e3dee9)!important;box-sizing:border-box}}
.slotimgcol .empty{{aspect-ratio:1/1;display:grid;place-items:center;box-sizing:border-box}}
#pop img,#slotPop img{{object-fit:contain!important;object-position:center!important;background:#fff!important;border:1px solid var(--line,#e3dee9);box-sizing:border-box}}
#lb img{{width:auto;height:auto;object-fit:contain;object-position:center;background:#fff;box-sizing:border-box}}
/* 綜合活動彈框：導覽預留高度不遮答案，內容一屏、字級隨高度自動縮小 */
html body #slotPop .box{{display:flex!important;flex-direction:column!important;max-height:94dvh!important;overflow:hidden!important}}
html body #slotPop .badge2,html body #slotPop .popsecs{{flex:0 0 auto!important}}
html body #slotPop .actpop-card{{flex:1 1 auto!important;min-height:0!important;overflow-y:auto!important;scrollbar-width:none}}
html body #slotPop .qa{{flex:0 0 auto!important;overflow:visible!important}}
html body #slotPop .slotpop-img{{flex:1 1 min(42dvh,calc(94dvh - 420px))!important;min-height:0!important;position:relative!important}}
html body #slotPop .slotpop-desc{{flex:0 0 auto!important}}
html body #slotPop .popnav{{position:static!important;flex:0 0 auto!important;margin-top:10px!important;padding:0!important}}
html body #slotPop .qa .q .g,html body #slotPop .qa .a .g,html body #slotPop .actpop-ex .g{{font-size:clamp(22px,min(4.8vw,3.6dvh),36px)!important;line-height:1.45!important}}
html body.proj-big #slotPop .qa .q .g,html body.proj-big #slotPop .qa .a .g,html body.proj-big #slotPop .actpop-ex .g{{font-size:clamp(28px,min(6vw,5.4dvh),56px)!important}}
@media(max-width:640px){{html body #slotPop .qa .q .g,html body #slotPop .qa .a .g,html body #slotPop .actpop-ex .g{{font-size:clamp(20px,min(6.6vw,3.5dvh),26px)!important}}html body.proj-big #slotPop .qa .q .g,html body.proj-big #slotPop .qa .a .g{{font-size:clamp(22px,min(7vw,4dvh),30px)!important}}}}
/* 對話彈框：導覽預留高度不遮字，內容一屏、字級隨高度自動縮小（比照第9冊第4單元綜合活動彈框） */
html body #dlgPop .box{{display:flex!important;flex-direction:column!important;max-height:94dvh!important;overflow:hidden!important}}
html body #dlgPop .rolepill{{flex:0 0 auto!important;align-self:center!important}}
html body #dlgPop .g,html body #dlgPop .z{{flex:0 1 auto!important;min-height:0!important;overflow-y:auto!important;scrollbar-width:none}}
html body #dlgPop .popnav{{position:static!important;flex:0 0 auto!important;margin-top:10px!important;padding:0!important}}
html body #dlgPop .g{{font-size:clamp(23px,min(5.2vw,4.6dvh),44px)!important;line-height:1.45!important}}
@media(max-width:640px){{html body #dlgPop .g{{font-size:clamp(21px,min(7.6vw,4.2dvh),30px)!important}}}}
</style>
<script>
(function(){{
var PANES={{lesson:["video","lesson"],vocab:["vocab"],act:["act"],order:["order"],task:["task"],
 cards:["journey","cards"],script:["script"],culture:["culture"],howto:["howto"]}};
var LABEL={{lesson:"課文",vocab:"詞彙",act:"綜合活動",order:"語序練習",task:"任務卡",
 cards:"任務卡",script:"大挑戰",culture:"聾人文化",howto:"玩法說明"}};
var nav=document.querySelector("nav:not(.room-pick)");
if(!nav)return;
var tabs={{}};
nav.querySelectorAll('a[href^="#"]').forEach(function(a){{
 var id=a.getAttribute("href").slice(1);
 if(id==="video"){{a.remove();return;}}
 if(!PANES[id]||!document.getElementById(id))return;
 a.textContent=LABEL[id]||a.textContent;
 a.setAttribute("role","tab");a.dataset.tab=id;tabs[id]=a;
 a.addEventListener("click",function(e){{e.preventDefault();setTab(id,true);}});
}});
var keys=Object.keys(tabs);if(!keys.length)return;
var cur=keys[0];
var hash=(location.hash||"").slice(1);
if(hash==="video")hash="lesson";
if(tabs[hash])cur=hash;
function setTab(id,scroll){{
 if(!tabs[id])return;cur=id;
 keys.forEach(function(k){{
  tabs[k].classList.toggle("tab-on",k===id);
  tabs[k].setAttribute("aria-selected",k===id?"true":"false");
  PANES[k].forEach(function(sid){{var el=document.getElementById(sid);
   if(el)el.classList.toggle("tab-hidden",k!==id);}});
 }});
 var at=tabs[id];if(at){{var al=at.offsetLeft,ar=al+at.offsetWidth;
  if(al<nav.scrollLeft+8)nav.scrollLeft=Math.max(0,al-8);
  else if(ar>nav.scrollLeft+nav.clientWidth-8)nav.scrollLeft=ar-nav.clientWidth+8;}}
 if(scroll){{var y=nav.getBoundingClientRect().top+window.scrollY-4;
  window.scrollTo({{top:Math.max(0,y),behavior:"smooth"}});}}
}}
window.setTab=setTab;
/* 單元1：投影大字已刪除（使用者決定，彈窗已可放大） */
document.body.classList.remove("proj-big");
function navFade(){{var can=nav.scrollWidth>nav.clientWidth+2;
 nav.classList.toggle("nav-scrollable",can);
 nav.classList.toggle("nav-end",!can||nav.scrollLeft+nav.clientWidth>=nav.scrollWidth-2);}}
nav.addEventListener("scroll",navFade,{{passive:true}});
window.addEventListener("resize",navFade);
requestAnimationFrame(navFade);setTimeout(navFade,300);
/* 單元1不讀取其他頁面的投影大字保存狀態 */
setTab(cur,false);
["goStation","openCard"].forEach(function(fn){{
 if(typeof window[fn]==="function"){{var orig=window[fn];
  window[fn]=function(){{setTab("cards",false);return orig.apply(this,arguments);}};}}
}});

/* 對話劇本句子彈窗：點一句放大，上一句/下一句切換（編輯模式不開） */
var dlgRows=[],dlgIdx=-1;
var dlgPop=document.createElement("div");dlgPop.id="dlgPop";
dlgPop.innerHTML='<div class="box" role="dialog" aria-label="對話句子">'
 +'<button type="button" class="x" aria-label="關閉">✕</button>'
 +'<span class="rolepill"></span><div class="g"></div><div class="z"></div>'
 +'<div class="popnav"><button type="button" class="prev">‹ 上一句</button>'
 +'<span class="popcount"></span><button type="button" class="next">下一句 ›</button></div></div>';
document.body.appendChild(dlgPop);
var scriptBox=document.getElementById("scriptBox");
/* 單元1：劇本提示段已刪除（使用者打叉） */
function dlgCollect(row){{
 var sel="#scriptBox .line,#scriptBox .script-line";
 return Array.prototype.slice.call(document.querySelectorAll(sel))
  .filter(function(r){{return !r.querySelector("input,select,textarea");}});}}
function dlgRender(){{
 var row=dlgRows[dlgIdx];if(!row){{dlgClose();return;}}
 var roleEl=row.querySelector(".role,.role-tag");
 var gEl=row.querySelector(".g"),zEl=row.querySelector(".z,.t");
 var pill=dlgPop.querySelector(".rolepill");
 pill.textContent=roleEl?roleEl.textContent.trim():"句型範例";pill.style.display="";
 if(roleEl)pill.style.background=getComputedStyle(roleEl).backgroundColor;
 var box=dlgPop.querySelector(".box");
 box.style.borderLeftColor=getComputedStyle(row).borderLeftColor;
 box.style.background=getComputedStyle(row).backgroundColor;
 dlgPop.querySelector(".g").textContent=gEl?gEl.textContent.replace(/\s*（已修改）\s*$/,"").trim():"";
 var z=dlgPop.querySelector(".z");
 z.textContent=zEl?zEl.textContent.trim():"";z.style.display=z.textContent?"":"none";
 dlgPop.querySelector(".popcount").textContent="第 "+(dlgIdx+1)+" / 共 "+dlgRows.length+" 句";
 dlgPop.querySelector(".prev").disabled=dlgIdx<=0;
 dlgPop.querySelector(".next").disabled=dlgIdx>=dlgRows.length-1;
 box.scrollTop=0;}}
function dlgOpen(i,row){{dlgRows=dlgCollect(row);if(!dlgRows.length)return;
 dlgIdx=Math.max(0,Math.min(i,dlgRows.length-1));
 dlgRender();dlgPop.classList.add("open");}}
function dlgClose(){{dlgIdx=-1;dlgPop.classList.remove("open");}}
function dlgStep(d){{if(dlgIdx<0)return;var i=dlgIdx+d;
 if(i<0||i>=dlgRows.length)return;dlgIdx=i;dlgRender();}}
dlgPop.querySelector(".x").addEventListener("click",dlgClose);
dlgPop.querySelector(".prev").addEventListener("click",function(){{dlgStep(-1);}});
dlgPop.querySelector(".next").addEventListener("click",function(){{dlgStep(1);}});
dlgPop.addEventListener("click",function(e){{if(e.target===dlgPop)dlgClose();}});
document.addEventListener("click",function(e){{
 if(dlgPop.classList.contains("open"))return;
 var row=e.target.closest?e.target.closest("#scriptBox .line,#scriptBox .script-line"):null;
 if(!row)return;
 if(e.target.closest("button,input,select,textarea,a,label"))return;
 if(row.querySelector("input,select,textarea"))return;
 var rows=dlgCollect(row),i=rows.indexOf(row);if(i>=0)dlgOpen(i,row);}});
document.addEventListener("keydown",function(e){{
 if(!dlgPop.classList.contains("open"))return;
 var t=e.target;if(t&&/INPUT|TEXTAREA|SELECT/.test(t.tagName||""))return;
 if(e.key==="Escape")dlgClose();
 else if(e.key==="ArrowRight")dlgStep(1);
 else if(e.key==="ArrowLeft")dlgStep(-1);}});
var _dlgTouchX=null;
dlgPop.addEventListener("touchstart",function(e){{_dlgTouchX=e.changedTouches[0].clientX;}},{{passive:true}});
dlgPop.addEventListener("touchend",function(e){{if(_dlgTouchX===null)return;
 var dx=e.changedTouches[0].clientX-_dlgTouchX;_dlgTouchX=null;
 if(Math.abs(dx)>50)dlgStep(dx<0?1:-1);}},{{passive:true}});
window.__dlgPop={{open:dlgOpen,step:dlgStep,close:dlgClose,
 isOpen:function(){{return dlgPop.classList.contains("open");}},
 idx:function(){{return dlgIdx;}},count:function(){{return dlgRows.length;}}}};
}})();

</script></body></html>"""
    # 修復（2027-01-01）：原寫 index.html，每個單元依序覆蓋入口，最後變成單元5，
    # 且 main 呼叫未定義的 portal()。改寫 unit{n}.html，入口 index.html 不由 gen 產生、不覆蓋。
    open(os.path.join(OUT,"unit"+str(u["n"])+".html"),"w",encoding="utf-8").write(html)

# Muse 綜合任務資料（di-9ce-zong-he-ren-wu-qia App.tsx 的 STATIONS / SCRIPT_CATS 原文，顏色 var 換成 hex）
MISSION_DATA={'stations': [{'key': 's1', 'unit': '第 1 單元', 'name': '發現不舒服', 'emoji': '🌸', 'color': '#7c5cbf', 'soft': '#efe9fb', 'cultureTopic': '手語視訊服務', 'cultureText': '許多地方政府及民間機構皆有提供手語視訊服務，使聾人可即時獲得相關的服務。', 'cultureQs': ['手語視訊服務提供什麼樣的服務內容？', '什麼情況下，聾人可以申請手語翻譯視訊服務？'], 'vocab': '生病、頭痛、發燒、感冒、好像、可能、一點點、希望', 'cards': [{'id': 's1a', 'type': '情境任務', 'title': '小狗怪怪的', 'body': '你發現小狗不想吃東西、也不想走動，看起來身體不對勁。用手語告訴媽媽你的擔心，並說說你想怎麼做。', 'hint': '提示詞彙：好像／可能／生病／帶 去 看醫生／希望'}, {'id': 's1b', 'type': '情境任務', 'title': '我也感冒了', 'body': '你最近頭痛、有點發燒，不想吃飯，也睡不著覺。用手語告訴爸爸你的狀況，請他帶你去看醫生。', 'hint': '提示詞彙：頭 痛／發燒 一點點／吃飯 不／睡覺 不成／感冒 可能'}, {'id': 's1c', 'type': '手語表達', 'title': '打出這兩句', 'body': '請用臺灣手語打出下面的句子，注意「可能」放在句尾表示推測。', 'gloss': '我 狗 身體 不對 好像。牠 生病 可能。', 'trans': '我的小狗好像身體不對勁，牠可能是生病了。'}, {'id': 's1d', 'type': '手語表達', 'title': '醫生說的話', 'body': '請用臺灣手語打出下面的句子，注意「告訴（我）」的方向朝向自己。', 'gloss': '醫生 告訴（我）：「服藥 按時，病 痊癒 快 可以。」', 'trans': '醫生說：「按時吃藥，病就會好得快。」'}, {'id': 's1e', 'type': '聾人文化', 'title': '討論題 1：視訊服務幫什麼忙？', 'discuss': '手語視訊服務提供什麼樣的服務內容？', 'body': '任務：用手語回答這一題，向同學介紹手語視訊服務在做什麼——聾人對著視訊畫面打手語，畫面另一端的手語翻譯員把手語翻成口語說給對方聽；對方說話時，翻譯員再打手語給聾人看，讓聾人即時獲得服務。最後舉一個例子：半夜小狗不舒服，怎麼透過視訊問動物醫院？', 'hint': '回答要講到三件事：①畫面裡有手語翻譯員 ②手語和口語互相翻譯 ③不用等翻譯員到場，馬上就能溝通。'}, {'id': 's1f', 'type': '聾人文化', 'title': '討論題 2：什麼時候可以申請？', 'discuss': '什麼情況下，聾人可以申請手語翻譯視訊服務？', 'body': '任務：先和同學討論「什麼情況需要申請」，想出兩個情況（例如半夜身體不舒服要打電話給醫院、到公家機關辦事但現場沒有翻譯員），再選一個情況演出來：拿起手機打開視訊，用手語向翻譯員說明你需要什麼幫忙。演完用一句手語總結：需要和聽人溝通、身邊又沒有翻譯員時，就可以申請。', 'hint': '重點不是背答案，是想清楚：只要需要即時溝通、現場沒有人能翻譯，視訊服務就派得上用場。'}]}, {'key': 's2', 'unit': '第 2 單元', 'name': '動物醫院', 'emoji': '🌼', 'color': '#4a86c5', 'soft': '#e3f0fd', 'cultureTopic': '手語詞彙的臉部表情', 'cultureText': '伴隨手語詞彙的臉部表情會影響詞彙的意義。', 'cultureQs': ['請說明每組的臉部表情有什麼不一樣？', '伴隨這些詞彙的臉部表情，傳達什麼樣的意義？'], 'vocab': '動物醫院、檢查、量體溫、打針、發抖、緊張、害怕、一點點／很', 'cards': [{'id': 's2a', 'type': '情境任務', 'title': '我是動物醫生', 'body': '你是動物醫院的醫生，幫小狗做檢查、量體溫。小狗在發抖、很緊張，你要用手語安慰牠和牠的主人。', 'hint': '提示詞彙：檢查／量體溫／發抖／緊張 很／不害怕'}, {'id': 's2b', 'type': '情境任務', 'title': '小時候和現在', 'body': '演出兩個時期的你：小時候去醫院要打針，害怕極了；現在長大了，去看醫生一點也不害怕。注意臉部表情的變化！', 'hint': '提示詞彙：小時候／打針／害怕 很／現在／長大／不害怕'}, {'id': 's2c', 'type': '手語表達', 'title': '小狗好害怕', 'body': '請用臺灣手語打出下面的句子，「很」放在情緒詞後面，表情也要跟著加強。', 'gloss': '狗 發抖，牠 緊張 很，害怕 很。', 'trans': '小狗在發抖，牠很緊張，也很害怕。'}, {'id': 's2d', 'type': '手語表達', 'title': '我長大了', 'body': '請用臺灣手語打出下面的句子，分清楚「以前」和「現在」。', 'gloss': '我 小時候 去 醫院，打針 要，我 害怕 很。我 現在 長大，去 看醫生 不害怕。', 'trans': '我小時候去醫院，還要打針，我害怕極了。我現在已經長大，再也不害怕去看醫生了。'}, {'id': 's2e', 'type': '聾人文化', 'title': '討論題 1：表情差在哪裡？', 'discuss': '請說明每組的臉部表情有什麼不一樣？', 'body': '任務：用課本的三組詞回答這一題——開心／很開心、擔心／很擔心、害怕／很害怕。每組先打程度輕的、再打程度重的，打完停下來，用手語說明兩次的臉部表情差在哪裡：眉毛抬多高、眼睛睜多大、嘴巴張多開、頭和肩膀有沒有跟著動。說明完請同學指出哪一次是「很」。', 'hint': '比較時盯著三個地方看：眉毛、眼睛、嘴巴。程度越強，表情通常越誇張、動作也越大。'}, {'id': 's2f', 'type': '聾人文化', 'title': '討論題 2：表情在說什麼？', 'discuss': '伴隨這些詞彙的臉部表情，傳達什麼樣的意義？', 'body': '任務：先玩猜程度——選一個情緒詞（開心、擔心、害怕、緊張），打「一點點」和「很」兩個版本，請同學猜哪個程度比較強。猜完後用手語回答這一題：臉部表情不是裝飾，它會改變詞彙的意義，告訴對方感覺有多強；表情不對，意思就會不一樣。最後連結課文：小狗「緊張 很、害怕 很」時，臉要怎麼配合？打一次給大家看。', 'hint': '回答的結論句可以這樣打：表情／意思／不一樣／程度／告訴（對方）。'}]}, {'key': 's3', 'unit': '第 3 單元', 'name': '醫生的叮嚀', 'emoji': '🍀', 'color': '#c79a3b', 'soft': '#fff3d6', 'cultureTopic': '友善的就醫環境', 'cultureText': '聾人可以申請手語翻譯員陪同就醫，以協助與醫護人員之間的溝通。', 'cultureQs': ['手語翻譯員如何協助聾人和醫護人員溝通？', '如果就醫前沒有申請手語翻譯員陪同，聾人可以如何跟醫護人員溝通？'], 'vocab': '拉肚子、叮嚀、要（確定的表情）、記得、清淡、照顧、幸福', 'cards': [{'id': 's3a', 'type': '情境任務', 'title': '醫生的叮嚀', 'body': '你是醫生，小狗常拉肚子。你要叮嚀主人：一定要注意小狗的食物、吃清淡一點、按時服藥。記得用「要（確定的表情）」！', 'hint': '提示詞彙：叮嚀（你們）／食物 注意／清淡／服藥 按時'}, {'id': 's3b', 'type': '情境任務', 'title': '媽媽照顧我', 'body': '你拉肚子了，媽媽叮嚀你吃清淡、多喝水，還照顧你。用手語說說你的感覺，並謝謝媽媽。', 'hint': '提示詞彙：記得／叮嚀（我）／照顧（我）／感覺 幸福'}, {'id': 's3c', 'type': '手語表達', 'title': '一定要注意', 'body': '請用臺灣手語打出下面的句子，「要」的時候鼓起雙頰再點頭，表示一定要。', 'gloss': '醫生 叮嚀（我們）：「狗 食物 注意 要（確定的表情）。」', 'trans': '醫生叮嚀我們：「一定要注意小狗的食物。」'}, {'id': 's3d', 'type': '手語表達', 'title': '感覺好幸福', 'body': '請用臺灣手語打出下面的句子，注意「照顧（我）」的掌心方向朝向自己。', 'gloss': '我 生病，媽媽 照顧（我），感覺 幸福。', 'trans': '我生病，媽媽照顧我，感覺好幸福。'}, {'id': 's3e', 'type': '聾人文化', 'title': '討論題 1：翻譯員怎麼幫忙？', 'discuss': '手語翻譯員如何協助聾人和醫護人員溝通？', 'body': '任務：三人一組演出來回答這一題——一位演聾人病人、一位演醫生、一位演手語翻譯員。醫生說「哪裡不舒服？」翻譯員打手語給病人看；病人打手語說「肚子痛、拉肚子常常」，翻譯員說出口語給醫生聽；醫生叮嚀「食物注意要、服藥按時」，翻譯員再打手語傳回去。演完用手語總結：翻譯員在中間把口語和手語互相翻譯，兩邊才懂彼此的意思。', 'hint': '翻譯員要站在病人看得清楚的位置；誰說話，就把誰的話翻給另一邊，不自己加意見。'}, {'id': 's3f', 'type': '聾人文化', 'title': '討論題 2：沒申請翻譯員怎麼辦？', 'discuss': '如果就醫前沒有申請手語翻譯員陪同，聾人可以如何跟醫護人員溝通？', 'body': '任務：先討論、想出兩個沒有翻譯員時的溝通方法（例如用紙筆寫字、用手機打字給醫護人員看、打開手語視訊服務請線上翻譯員幫忙），選一個方法兩人演出來：病人用這個方法告訴醫生「我拉肚子常常、肚子痛」，醫生也要回應。演完用手語比較：哪個方法最清楚？為什麼？', 'hint': '回想第 1 站學的「手語視訊服務」——沒申請到陪同翻譯員時，它就是備案之一。'}]}, {'key': 's4', 'unit': '第 4 單元', 'name': '哄狗狗吃藥', 'emoji': '🌹', 'color': '#e08a57', 'soft': '#ffece0', 'cultureTopic': '手語翻譯畫面的比例及位置', 'cultureText': '電視業者提供手語翻譯服務時，應注意手語翻譯畫面的比例和位置，讓聾人可以看清楚畫面的內容，以保障聾人的資訊權。', 'cultureQs': ['手語翻譯畫面的比例和位置有什麼規定？', '若畫面太小或位置不對，對聾人的資訊取得會有什麼影響？'], 'vocab': '怎麼辦、力、餅乾、好不好、苦、甜、糖果、巧克力', 'cards': [{'id': 's4a', 'type': '情境任務', 'title': '小狗不吃藥', 'body': '小狗生病了，你照顧牠，可是牠不肯吃藥。用手語想辦法哄牠：吃完藥就給餅乾，好不好？', 'hint': '提示詞彙：怎麼辦／乖／服藥 快／餅乾 給（你）／好不好'}, {'id': 's4b', 'type': '情境任務', 'title': '我也怕藥苦', 'body': '兩人一組演出：你小時候生病、沒有力氣，怕藥苦不想吃；媽媽說吃完藥可以吃一顆糖果，吃到甜的就不苦了。', 'hint': '提示詞彙：力 沒有／藥 苦／害怕／糖果／甜'}, {'id': 's4c', 'type': '手語表達', 'title': '哄小狗吃藥', 'body': '請用臺灣手語打出下面的句子，「好不好」放在句尾詢問對方的意願。', 'gloss': '狗 服藥 不，怎麼辦？狗 乖，服藥 快，吃 完，我 餅乾 給（你）吃，好不好？', 'trans': '小狗不吃藥，該怎麼辦才好？小狗乖，快吃藥，吃完藥，我拿餅乾給你吃，好不好？'}, {'id': 's4d', 'type': '手語表達', 'title': '我和小狗一樣', 'body': '請用臺灣手語打出下面的句子。', 'gloss': '我 以前 生病，力 沒有。藥 苦 我 害怕，服藥 不，我 狗 我們兩個 一樣。', 'trans': '我以前生病的時候，沒有力氣。我害怕藥的苦味，不想吃藥，我和小狗一樣。'}, {'id': 's4e', 'type': '聾人文化', 'title': '討論題 1：畫面要多大、放哪裡？', 'discuss': '手語翻譯畫面的比例和位置有什麼規定？', 'body': '任務：依課本的說法回答這一題——電視業者提供手語翻譯時，要注意畫面的比例和位置，讓聾人看得清楚。先用雙手比出一個「太小」的框，再比出一個「夠大」的框，用手語說明差別：畫面要大到看得清楚翻譯員的手、臉和上半身；位置要固定、不要被字幕或新聞畫面擋住。你是電視台的人，最後用手語向聾人觀眾保證你們會怎麼做。', 'hint': '課本的重點不是背數字，是兩個原則：比例夠大看得清、位置不被擋住，這樣才保障聾人的資訊權。'}, {'id': 's4f', 'type': '聾人文化', 'title': '討論題 2：畫面太小會怎樣？', 'discuss': '若畫面太小或位置不對，對聾人的資訊取得會有什麼影響？', 'body': '任務：先想一個情境——電視正在播颱風警報或就醫資訊，手語翻譯畫面卻小小的、還被字幕擋住一半。討論：聾人觀眾會漏掉什麼？可能發生什麼事？討論完用手語發表你的答案，要講到「資訊權」：聽人聽得到的新聞，聾人也應該看得懂；畫面太小或位置不對，就是讓聾人拿不到同樣的資訊。', 'hint': '發表可以這樣開頭：畫面／太小／看不清楚／資訊／漏掉／不公平。'}]}, {'key': 's5', 'unit': '第 5 單元', 'name': '康復去公園', 'emoji': '🌸', 'color': '#2e9e77', 'soft': '#e0f8ec', 'cultureTopic': '身體部位的手語表達方式', 'cultureText': '這些身體部位皆有相同的表達策略。（耳朵、眼睛、喉嚨、肚子、手、手腕、頭）', 'cultureQs': ['臺灣手語如何表達身體部位的名稱？', '如果某個身體部位疼痛，臺灣手語會如何表達？'], 'vocab': '痊癒、恢復、健康、無聊、沒有辦法、公園、散步、玩飛盤、快樂', 'cards': [{'id': 's5a', 'type': '情境任務', 'title': '去公園玩吧！', 'body': '小狗痊癒了！用手語邀請朋友一起去公園散步、玩飛盤，說說你們追來追去有多快樂。', 'hint': '提示詞彙：痊癒／公園／散步／玩飛盤／追來追去／快樂'}, {'id': 's5b', 'type': '情境任務', 'title': '生病和康復', 'body': '說說小狗生病期間你有多無聊、什麼事沒有辦法做；現在牠恢復健康了，生活有什麼不一樣？', 'hint': '提示詞彙：期間／沒有辦法／無聊／恢復 健康／現在／可以'}, {'id': 's5c', 'type': '手語表達', 'title': '狗狗痊癒了', 'body': '請用臺灣手語打出下面的句子，注意這是狗的「跑來跑去」打法。', 'gloss': '狗 病 痊癒，現在 吃 喝 能，（狗）跑來跑去 可以，以前 一樣。', 'trans': '小狗的病痊癒了，現在能吃能喝，可以跑來跑去，跟以前一樣。'}, {'id': 's5d', 'type': '手語表達', 'title': '快樂的生活', 'body': '請用臺灣手語打出下面的句子，注意「照顧」的方向：我照顧牠、牠照顧我。', 'gloss': '我 照顧（牠），（牠）照顧（我）偶爾，這 生活 快樂 棒！', 'trans': '我照顧牠，有時牠照顧我，這樣的生活好快樂！'}, {'id': 's5e', 'type': '聾人文化', 'title': '討論題 1：身體部位怎麼打？', 'discuss': '臺灣手語如何表達身體部位的名稱？', 'body': '任務：用課本列的部位回答這一題——耳朵、眼睛、喉嚨、肚子、手、手腕、頭，逐一打出來給同學看。打完用手語說明它們共同的表達策略：這些部位的手語都和身體本身有關，常常直接指出或碰觸那個部位，看的人一看就知道在說哪裡。最後請同學跟著打一次，檢查大家指的位置對不對。', 'hint': '課本說這些部位「皆有相同的表達策略」——你的任務就是把這個策略示範並說出來。'}, {'id': 's5f', 'type': '聾人文化', 'title': '討論題 2：哪裡痛怎麼打？', 'discuss': '如果某個身體部位疼痛，臺灣手語會如何表達？', 'body': '任務：先玩猜猜哪裡痛——選一個身體部位，演出「那裡痛」：先指出部位、再打「痛」，臉部表情也要配合（回想第 2 站，表情會傳達程度），請同學猜是哪裡痛、痛得厲害還是輕微。猜完用手語總結回答這一題的公式：部位＋痛，表情告訴對方有多痛。最後連結課文：小狗拉肚子、肚子不舒服，可以怎麼打？', 'hint': '公式記起來：先指部位，再打「痛」；表情越誇張，代表越痛。'}]}], 'cats': [{'key': 'family', 'title': '陪伴的人物', 'from': '第1單元', 'color': '#d3c2f0', 'def': 1, 'options': [{'label': '爸爸', 'g': '爸爸', 't': '爸爸'}, {'label': '媽媽', 'g': '媽媽', 't': '媽媽'}, {'label': '哥哥', 'g': '哥哥', 't': '哥哥'}, {'label': '姊姊', 'g': '姊姊', 't': '姊姊'}, {'label': '爺爺', 'g': '爺爺', 't': '爺爺'}, {'label': '奶奶', 'g': '奶奶', 't': '奶奶'}]}, {'key': 'symptom', 'title': '狗狗的症狀', 'from': '第1・3單元', 'color': '#d3c2f0', 'def': 0, 'options': [{'label': '常拉肚子', 'g': '拉肚子 常常', 't': '常拉肚子'}, {'label': '有點發燒', 'g': '發燒 一點點', 't': '有點發燒'}, {'label': '不想吃東西', 'g': '吃 不', 't': '不想吃東西'}, {'label': '發抖很緊張', 'g': '發抖，緊張 很', 't': '在發抖，很緊張'}, {'label': '沒有力氣', 'g': '力 沒有', 't': '沒有力氣'}]}, {'key': 'check', 'title': '檢查項目', 'from': '第2單元', 'color': '#b7d7f5', 'def': 0, 'options': [{'label': '做檢查', 'g': '檢查', 't': '做檢查'}, {'label': '量體溫', 'g': '量體溫 檢查', 't': '量體溫，做檢查'}, {'label': '打針', 'g': '打針', 't': '打針'}]}, {'key': 'advice', 'title': '醫生的叮嚀', 'from': '第3單元', 'color': '#f3dc9e', 'def': 0, 'options': [{'label': '注意食物', 'g': '食物 注意 要（確定的表情）', 't': '一定要注意食物'}, {'label': '吃清淡', 'g': '吃 清淡 要', 't': '要吃清淡的食物'}, {'label': '按時服藥', 'g': '服藥 按時 要', 't': '要按時服藥'}, {'label': '多喝水', 'g': '喝水 多 要', 't': '要多喝水'}]}, {'key': 'reward', 'title': '哄吃藥的獎勵', 'from': '第4單元', 'color': '#f8c39c', 'def': 0, 'options': [{'label': '餅乾', 'g': '餅乾', 't': '餅乾'}, {'label': '糖果', 'g': '糖果 一', 't': '一顆糖果'}, {'label': '巧克力', 'g': '巧克力', 't': '巧克力'}, {'label': '冰淇淋', 'g': '冰淇淋', 't': '冰淇淋'}]}, {'key': 'culture', 'title': '聾人文化情境', 'from': '聾人文化', 'color': 'var(--accent)', 'def': 1, 'options': [{'label': '手語視訊服務', 'g': '手語 視訊 服務 用', 't': '用手語視訊服務'}, {'label': '翻譯員陪同就醫', 'g': '手語 翻譯員 陪同 就醫', 't': '請手語翻譯員陪同就醫'}, {'label': '電視手語翻譯畫面', 'g': '電視 手語 翻譯 畫面 看', 't': '看電視的手語翻譯畫面'}]}, {'key': 'activity', 'title': '康復後的活動', 'from': '第5單元', 'color': '#a9e6c8', 'def': 1, 'options': [{'label': '公園散步', 'g': '公園 散步', 't': '去公園散步'}, {'label': '玩飛盤', 'g': '公園 玩飛盤', 't': '去公園玩飛盤'}, {'label': '追來追去', 'g': '公園 追來追去', 't': '在公園追來追去'}, {'label': '爬山', 'g': '爬山', 't': '去爬山'}, {'label': '旅遊', 'g': '旅遊', 't': '去旅遊'}]}, {'key': 'mood', 'title': '快樂的結尾', 'from': '第5單元', 'color': '#a9e6c8', 'def': 0, 'options': [{'label': '好快樂', 'g': '快樂 很', 't': '好快樂'}, {'label': '好幸福', 'g': '幸福', 't': '好幸福'}, {'label': '好開心', 'g': '開心 很', 't': '好開心'}]}]}

# 綜合任務比照單元1模板（2026-12-27 使用者：以單元1為模板）：劇本語序/中文
# 與課文同字級、選項收進同一張卡左欄對齊、角色單層膠囊、隱藏開關式；
# 按鈕/彈窗字級已由 BUTTON_MATCH_CSS/POPUP_FONT_CSS 統一。
MISSION_TEMPLATE_CSS = r"""
html body.mission #script .script-line .g,html body.mission #script .script-line input[aria-label="手語句子"]{
font-size:clamp(23px,5.2vw,31px)!important;font-weight:800!important;line-height:1.45!important}
html body.mission #script .script-line .t,html body.mission #script .script-line input[aria-label="中文翻譯"]{
font-size:16px!important;font-weight:600!important;line-height:1.5!important;margin-top:3px!important}
html body.mission .task-card .gloss .g{font-size:clamp(23px,5.2vw,31px)!important;font-weight:800!important;line-height:1.45!important}
html body.mission .task-card .gloss .t{font-size:16px!important;font-weight:600!important;line-height:1.5!important;margin-top:3px!important}
html body.mission #script .role-tag{display:inline-flex!important;align-items:center!important;justify-content:center!important;
height:34px!important;min-height:34px!important;min-width:56px!important;padding:0 14px!important;box-sizing:border-box!important;
border-radius:999px!important;font-size:14px!important;font-weight:700!important;line-height:1!important;white-space:nowrap!important}
html body.mission #catGrid{display:block!important;background:linear-gradient(150deg,#ffffff,color-mix(in srgb,var(--accent,#7c5cbf) 6%,#fff))!important;
border:1px solid var(--ub)!important;border-radius:18px!important;padding:4px 14px!important;margin:14px 0!important;box-shadow:0 4px 14px rgba(93,100,117,.07)!important}
html body.mission #catGrid .cat-box{position:relative!important;background:transparent!important;border:0!important;border-radius:0!important;
box-shadow:none!important;margin:0!important;padding:8px 0 8px 150px!important;min-height:34px!important;box-sizing:border-box!important}
html body.mission #catGrid .cat-box+.cat-box{border-top:1px solid color-mix(in srgb,var(--accent,#7c5cbf) 16%,#fff)!important}
html body.mission #catGrid .cat-box h3{position:absolute!important;left:0!important;top:50%!important;transform:translateY(-50%)!important;
width:138px!important;margin:0!important;padding-right:8px!important;box-sizing:border-box!important;
font-size:14px!important;font-weight:700!important;line-height:1.35!important;color:var(--navy)!important;display:block!important}
html body.mission #catGrid .cat-box h3 .from{display:inline-block!important;margin-left:4px!important;font-size:11px!important;padding:1px 7px!important}
html body.mission #catGrid .opt-row{display:flex!important;flex-wrap:wrap!important;gap:6px!important;align-items:center!important}
html body.mission #catGrid .opt-row button.opt{margin:0!important}
html body.mission #catGrid .opt-row button.opt.sel::before{content:"✓ "!important}
html body.mission .toggle-row{display:flex!important;flex-wrap:wrap!important;gap:6px!important;align-items:center!important}
html body.mission button.u1-switch{display:inline-flex!important;align-items:center!important;gap:6px!important}
html body.mission .u1-sw-track{flex:0 0 auto!important;width:36px!important;height:20px!important;border-radius:999px!important;
background:linear-gradient(135deg,#ddd6ef,#cfc6e8)!important;position:relative!important;transition:background .18s!important;
box-shadow:inset 0 1px 3px rgba(51,56,118,.22)!important}
html body.mission .u1-sw-knob{position:absolute!important;top:2px!important;left:2px!important;width:16px!important;height:16px!important;
border-radius:50%!important;background:#fff!important;box-shadow:0 1px 4px rgba(51,56,118,.35)!important;transition:transform .18s!important}
html body.mission button.u1-switch[aria-checked="true"] .u1-sw-track{
background:linear-gradient(135deg,color-mix(in srgb,var(--accent,#7c5cbf) 72%,#333876),var(--accent,#7c5cbf))!important}
html body.mission button.u1-switch[aria-checked="true"] .u1-sw-knob{transform:translateX(16px)!important}
html body.mission .u1-sw-state{font-weight:700!important;color:var(--navy)!important}
html body.mission button.u1-switch[aria-checked="false"] .u1-sw-state{color:#8a90a8!important}
@media(max-width:640px){
html body.mission #script .role-tag{height:32px!important;min-height:32px!important;min-width:52px!important;padding:0 11px!important;font-size:13.5px!important}
html body.mission #catGrid{padding:2px 10px!important;border-radius:16px!important}
html body.mission #catGrid .cat-box{padding:7px 0 7px 112px!important;min-height:32px!important}
html body.mission #catGrid .cat-box h3{width:104px!important;padding-right:6px!important;font-size:13.5px!important}
html body.mission #catGrid .opt-row{gap:5px!important}
html body.mission button.u1-switch{gap:5px!important}
html body.mission .u1-sw-track{width:32px!important;height:18px!important}
html body.mission .u1-sw-knob{width:14px!important;height:14px!important}
html body.mission button.u1-switch[aria-checked="true"] .u1-sw-knob{transform:translateX(14px)!important}
}
@media(max-width:380px){
html body.mission #script .role-tag{padding:0 9px!important;font-size:12.5px!important}
html body.mission #catGrid .cat-box{padding-left:104px!important}
html body.mission #catGrid .cat-box h3{width:96px!important;font-size:12.5px!important}
html body.mission button.u1-switch{gap:4px!important}
html body.mission .u1-sw-track{width:28px!important;height:16px!important}
html body.mission .u1-sw-knob{width:12px!important;height:12px!important}
html body.mission button.u1-switch[aria-checked="true"] .u1-sw-knob{transform:translateX(12px)!important}
}
"""

def mission():
    # 綜合任務字體與按鍵框大小跟隨單元1，不套縮小覆寫
    css=(CSS%theme(U[0]))+PASTEL_CSS+VOCAB_POP_FIT_CSS+EDIT_SWITCH_CSS+BUTTON_MATCH_CSS+POPUP_FONT_CSS+MISSION_TEMPLATE_CSS+LIB_CSS+SLOT_IMG_FIT_CSS+UNIT_BG_CSS
    html=r"""<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;700;900&family=Noto+Serif+TC:wght@600;700;900&display=swap" rel="stylesheet">
<title>第9冊綜合任務卡｜陪狗狗走完生病到康復</title>__UNITBGHEAD__<style>__CSS__
/* 2026-12-26 比照第10冊綜合任務標準：地圖、導覽列、站別色系 */
body.mission{--icon:color-mix(in srgb,var(--accent) 76%,#333876);--accentline:var(--accent);--accentsoft2:color-mix(in srgb,var(--accent) 16%,#fff);--border:color-mix(in srgb,var(--accent) 34%,#fff);--line:color-mix(in srgb,var(--accent) 34%,#fff);
--u1:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent) 10%,#fff) 55%,color-mix(in srgb,var(--accent) 18%,#fff));
--u2:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent) 18%,#fff) 55%,color-mix(in srgb,var(--accent) 30%,#fff));
--u3:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent) 28%,#fff) 55%,color-mix(in srgb,var(--accent) 44%,#fff));
--ub:color-mix(in srgb,var(--accent) 45%,#fff);--ub2:color-mix(in srgb,var(--accent) 62%,#fff)}
body.mission nav.pill{background:linear-gradient(135deg,rgba(255,255,255,.95),color-mix(in srgb,var(--accent) 10%,#fff))!important;border-top:1px solid var(--ub)!important;border-bottom:1px solid var(--ub)!important}
body.mission nav.pill a,body.mission nav.pill button.proj-btn{background:var(--u1)!important;border:1.5px solid var(--ub)!important;color:var(--navy)!important}
body.mission nav.pill a.home{background:var(--u2)!important;border-color:var(--ub2)!important}
body.mission nav.pill a:hover,body.mission nav.pill button.proj-btn:hover{background:var(--u2)!important;color:var(--navy)!important}
body.mission nav.pill a.tab-on,body.mission nav.pill button.proj-btn.on{background:var(--u3)!important;border-color:var(--ub2)!important;color:var(--navy)!important;box-shadow:inset 0 -3px 0 var(--accent),0 3px 10px rgba(85,101,124,.12)!important}
body.mission .journey{padding:16px 12px 14px;border-radius:20px}
body.mission .journey h2{font-size:19px;line-height:1.35;margin:0}
body.mission .journey .hint{font-size:13px;line-height:1.55;margin:4px auto 12px;max-width:30em}
body.mission .journey-track{gap:6px;align-items:stretch}
body.mission .journey-track::before{display:none}
body.mission .station-btn{height:100%;gap:5px;padding:9px 2px 10px!important;border:1px solid color-mix(in srgb,var(--sc,#a98fd8) 38%,#fff);border-radius:16px;background:linear-gradient(160deg,rgba(255,255,255,.92),var(--sc-soft,#f1edf6));box-shadow:0 3px 10px rgba(93,100,117,.07)}
body.mission .station-btn.active{border-color:color-mix(in srgb,var(--sc,#a98fd8) 62%,#fff);box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--sc,#a98fd8) 35%,#fff),0 4px 12px rgba(93,100,117,.10)}
body.mission .station-dot{width:48px;height:48px;font-size:22px}
body.mission .station-name{min-height:2.6em;align-items:center;font-size:13px;line-height:1.3}
body.mission .station-unit,body.mission .station-progress{font-size:11px;line-height:1.35;white-space:nowrap}
body.mission nav.pill{display:flex!important;flex-wrap:nowrap!important;align-items:center!important;gap:6px!important;padding:8px 10px!important;overflow-x:auto!important;overflow-y:hidden!important;scrollbar-width:none;-webkit-overflow-scrolling:touch;scroll-padding:8px;border-radius:0!important;border-left:0!important;border-right:0!important;box-shadow:none!important;-webkit-mask-image:none!important;mask-image:none!important}
body.mission nav.pill::-webkit-scrollbar{display:none}
body.mission nav.pill a,body.mission nav.pill button.proj-btn{display:inline-flex!important;align-items:center!important;justify-content:center!important;flex:0 0 auto!important;width:auto!important;min-width:max-content!important;height:36px!important;min-height:36px!important;padding:0 14px!important;margin:0!important;font-size:14px!important;line-height:1!important;white-space:nowrap!important;overflow:visible!important;text-align:center;box-sizing:border-box;border-radius:999px!important}
@media(max-width:640px){
 body.mission .journey{padding:15px 9px 12px}
 body.mission .journey-track{gap:5px}
 body.mission .station-btn{padding:8px 1px 9px!important;border-radius:14px}
 body.mission .station-dot{width:44px;height:44px;font-size:20px}
 body.mission .station-name{font-size:12.5px}
 body.mission nav.pill{gap:6px!important;padding:8px 10px!important}
 body.mission nav.pill a,body.mission nav.pill button.proj-btn{height:36px!important;min-height:36px!important;padding:0 13px!important;font-size:13.5px!important}
}
main.mwrap{max-width:1080px;padding:0 16px 64px}
@media (max-width:640px){main.mwrap{padding:0 16px 64px}}
</style></head><body class="mission"><div class="unit-topbar"><a href="https://tinas42527-wq.github.io/2026-12-22-festival-sign-language/portal.html" style="display:inline-flex;align-items:center;align-self:flex-start;margin:10px 14px 2px;padding:5px 11px;border:1px solid color-mix(in srgb,var(--accent,#7c5cbf) 55%,#fff);border-radius:999px;background:linear-gradient(135deg,#ffffff,color-mix(in srgb,var(--accent) 14%,#fff));color:#333876;font-family:'Noto Sans TC','PingFang TC','Microsoft JhengHei',sans-serif;font-size:13.5px;font-weight:700;line-height:1.35;text-decoration:none;box-shadow:inset 3px 0 0 var(--accent,#7c5cbf),0 3px 10px rgba(85,101,124,.10);position:relative;z-index:50">←回總入口</a>__UNITBGMENU__
<main class="mwrap">
<header class="mhero">
<span class="kicker">臺灣手語第九冊《狗狗生病了》・綜合單元</span>
<h1>綜合任務卡<br>陪狗狗走完生病到康復</h1>
<p class="sub">把第 1–5 單元的故事串成五站旅程：發現不舒服 → 動物醫院 → 醫生的叮嚀 → 哄狗狗吃藥 → 康復去公園。每站抽任務卡、用手語完成任務，還融入每單元的聾人文化主題，集滿五站的章！</p>
<img class="hero-img" src="__HERO__" alt="小狗從生病躺床、到動物醫院檢查、在家休養吃藥、最後康復在公園追飛盤的浪漫粉彩插圖">
</header>
<div class="journey" id="journey">
<h2>🗺️ 五站旅程地圖</h2>
<div class="journey-track" id="journeyTrack"></div>
<div id="allStamps"></div>
</div>
<nav class="pill" aria-label="頁面導覽"><a class="home" href="index.html">← 回本冊入口</a><a href="#cards">五關任務卡</a><a href="#script">大挑戰劇本</a><a href="#culture">聾人文化</a></nav>
<section class="block" id="cards">
<div class="sec-head"><h2>五關任務卡</h2></div>
<div class="deck-zone" id="deck"></div>
<div class="deck-actions" id="deckTools"></div>
<div id="deckEditor"></div>
</section>
<section class="block" id="script">
<div class="sec-head"><h2>綜合大挑戰劇本</h2></div>
<div class="deck-actions" style="justify-content:flex-start">
<button type="button" class="mbtn" onclick="randomScript()">🎲 隨機一組</button>
<button type="button" class="mbtn ghost edit-switch" id="scriptEditBtn" role="switch" aria-checked="false" aria-label="編輯劇本開關，目前未編輯" onclick="toggleScriptEdit()"><span class="es-lab">編輯劇本</span><span class="es-track" aria-hidden="true"><span class="es-knob"></span></span><span class="es-state">關</span></button>
<button type="button" class="mbtn ghost" onclick="restoreScript()">還原範例劇本</button>
<button type="button" class="mbtn ghost edit-switch" id="catEditBtn" role="switch" aria-checked="false" aria-label="編輯詞彙開關，目前未編輯" onclick="toggleCatEditM()"><span class="es-lab">編輯詞彙</span><span class="es-track" aria-hidden="true"><span class="es-knob"></span></span><span class="es-state">關</span></button>
<button type="button" class="mbtn ghost" onclick="resetMissionCats()">還原預設詞彙</button><span id="catMark"></span><span id="catSaveStatus" class="small"></span>
</div>
<div class="cat-grid" id="catGrid"></div><div id="catEdit" style="display:none"></div>
<div class="script-box" id="scriptBox"></div>
</section>
<section class="block" id="culture">
<div class="sec-head"><h2>聾人文化總覽</h2></div>
<div class="culture-grid" id="cultureGrid"></div>
</section>
<p class="mnotice" role="status" id="notice"></p>
<footer class="mfooter">
<p>臺灣手語第九冊《狗狗生病了》綜合單元・融合第 1–5 單元與聾人文化</p>
</footer>
</main>
<script>__ROOM_JS__
const MD=__DATA_JSON__;
const STATIONS=MD.stations;let SCRIPT_CATS=MD.cats;
const $=s=>document.querySelector(s);
function esc(s){return String(s==null?"":s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");}
/* 手語詞彙顯示以／隔開（只改顯示，不改儲存資料）；多空格=停頓，保留額外空格 */
function glossSep(s){return String(s==null?"":s)
 .replace(/( *)([／\/])( *)/g,(m,a,sl,b)=>"／"+" ".repeat(a&&b?a.length+b.length-2:Math.max(0,a.length+b.length-1)))
 .replace(/(\S)( +)(?=\S)/g,(m,a,sp)=>a==="／"?m:a+"／"+" ".repeat(sp.length-1));}

function confetti(){const cs=getComputedStyle(document.body);const cols=[cs.getPropertyValue('--accent').trim()||'#7c5cbf',cs.getPropertyValue('--c2').trim()||'#d3c2f0','#333876',cs.getPropertyValue('--c1').trim()||'#efe9fb',cs.getPropertyValue('--icon').trim()||'#704dad'];
 for(let i=0;i<70;i++){const d=document.createElement("div");d.className="confetti";
  const size=7+Math.random()*8;
  d.style.left=Math.random()*100+"vw";d.style.background=cols[Math.floor(Math.random()*cols.length)];
  d.style.width=size+"px";d.style.height=(Math.random()>.5?size:size*.45)+"px";
  d.style.animationDuration=(0.9+Math.random()*0.6)+"s";
  d.style.animationDelay=(Math.random()*.15)+"s";d.style.opacity=.95;
  d.style.borderRadius=Math.random()>.4?"50%":"3px";
  document.body.appendChild(d);setTimeout(()=>d.remove(),1800);}}
function shuffle(a){a=[...a];for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]];}return a;}
function loadJson(key){try{return JSON.parse(localStorage.getItem(key)||"null");}catch(_){return null;}}
function saveJson(key,v){try{if(v===null)localStorage.removeItem(key);else localStorage.setItem(key,JSON.stringify(v));}catch(_){}}
/* 任務卡組可編輯：雲端保存 book9MissionDeck（整包 deck+ts，還原寫 tombstone，
   ts 較新者勝；?room= 分流同大挑戰劇本）。舊版只存本機的裸卡組自動遷移上傳；
   有 room 時只讀本教室分流鍵，絕不讀共用版無後綴舊鍵（避免共用編輯滲入教室）。集章進度只存本機、依教室分開。 */
const DECK_CLOUD="https://tsl-learning-5681f-default-rtdb.asia-southeast1.firebasedatabase.app/book9MissionDeck"+ROOM_SUFFIX+".json";
const LS_DECK="book9-mission-deck"+ROOM_SUFFIX;
let deck={},deckTs=0,deckDeleted=false,deckDirty=false,deckCloudTs=0,deckSaveTimer=null;
function defaultDeck(){const d={};STATIONS.forEach(st=>d[st.key]=JSON.parse(JSON.stringify(st.cards)));return d;}
function normDeck(o){if(!o||typeof o!=="object")return null;const d={};let any=false;
 STATIONS.forEach(st=>{const s=o[st.key];
  if(Array.isArray(s)&&s.length&&s.every(c=>c&&typeof c==="object")){d[st.key]=JSON.parse(JSON.stringify(s));any=true;}
  else d[st.key]=JSON.parse(JSON.stringify(st.cards));});
 return any?d:null;}
function readDeckLocal(key){const sv=loadJson(key);if(!sv||typeof sv!=="object")return null;
 if(sv.deleted)return {deleted:true,ts:sv.ts||0};
 if(sv.deck){const d=normDeck(sv.deck);return d?{deck:d,ts:sv.ts||0}:null;}
 const d=normDeck(sv);return d?{deck:d,ts:1}:null;} /* 舊版裸卡組無 ts：視為最舊本機編輯，雲端為空時遷移上傳 */
(function(){let sv=readDeckLocal(LS_DECK);
 if(sv){deckTs=sv.ts||0;deckDeleted=!!sv.deleted;deck=deckDeleted?defaultDeck():sv.deck;}
 else deck=defaultDeck();})();
function deckIsEdited(){return JSON.stringify(deck)!==JSON.stringify(defaultDeck());}
function deckPayload(){return deckDeleted?{deleted:true,ts:deckTs}:{deck:deck,ts:deckTs};}
function persistDeck(){saveJson(LS_DECK,deckPayload());}
async function syncDeck(note){try{const d=await roomCloudData(DECK_CLOUD);const cts=(d&&d.ts)||0;deckCloudTs=Math.max(deckCloudTs,cts);
  const cloudDeck=d&&!d.deleted?normDeck(d.deck):null;
  if(d&&(d.deleted||cloudDeck)&&!deckDirty&&cts>=deckTs){
   /* 雲端較新（含還原 tombstone）：套用，不讓舊本機卡組復活；編輯中的草稿不覆蓋 */
   deckTs=cts;deckDeleted=!!d.deleted;deck=deckDeleted?defaultDeck():cloudDeck;
   persistDeck();if(!editingDeck)renderAll();
   if(note)notice(note+"・✓ 已保存");
   return;}
  if(deckTs>0){
   if(deckDirty&&cts>=deckTs){deckTs=cts+1;persistDeck();} /* 本次編輯為準，ts 推到雲端之上避免被舊資料蓋回 */
   persistDeck(); /* 舊格式：把升級後格式寫回本機（分流）鍵 */
   if(deckTs>cts||deckDirty){
    const pr=await fetch(DECK_CLOUD,{method:"PUT",headers:{"Content-Type":"application/json"},body:JSON.stringify(deckPayload())});
    if(!pr.ok)throw new Error(pr.status);}}
  deckDirty=false;
  if(note)notice(note+"・✓ 已保存");
 }catch(_){if(note)notice(note+"・已保存（本機，雲端失敗，連上網路後再改一次就會同步）");}}
async function loadDeckCloud(){await syncDeck("");}
function saveDeckCloud(note){deckDirty=true;
 deckTs=Math.max(Date.now(),deckTs+1,deckCloudTs+1);persistDeck();
 notice(note+"・保存到雲端中…");
 clearTimeout(deckSaveTimer);deckSaveTimer=setTimeout(()=>syncDeck(note),600);}
/* 集章進度（相容舊版 {"0-0":true} 格式） */
let done=[];
const LS_STAMPS="book9-mission-stamps"+ROOM_SUFFIX;
(function(){const s=loadJson(LS_STAMPS)||(!ROOM?(loadJson("book9-mission-stamps")||loadJson("book9-mission")):null);
 if(Array.isArray(s))done=s;
 else if(s&&typeof s==="object")Object.keys(s).forEach(k=>{if(!s[k])return;
  const m=k.match(/^(\d+)-(\d+)$/);
  if(m&&STATIONS[+m[1]]&&STATIONS[+m[1]].cards[+m[2]])done.push(STATIONS[+m[1]].cards[+m[2]].id);});})();
let stationKey="s1",currentCardId=null,drawnIds={},hideTrans=false,hideGloss=false,flipKey=0;
let editingDeck=false,deckDraft=null;
const station=()=>STATIONS.find(s=>s.key===stationKey)||STATIONS[0];
const stationCards=()=>deck[stationKey]||[];
const doneCount=key=>(deck[key]||[]).filter(c=>done.includes(c.id)).length;
const stationComplete=key=>{const c=deck[key]||[];return c.length>0&&c.every(x=>done.includes(x.id));};
const allComplete=()=>STATIONS.every(s=>stationComplete(s.key));
function notice(t){$("#notice").textContent=t||"";}
function stStyle(s){return "--sc:"+s.color+";--sc-soft:"+s.soft;}
function renderJourney(){
 $("#journeyTrack").innerHTML=STATIONS.map(s=>
  '<button type="button" class="station-btn'+(s.key===stationKey?" active":"")+'" style="'+stStyle(s)+'" aria-label="前往'+esc(s.unit)+" "+esc(s.name)+'" onclick="goStation(\''+s.key+'\')">'
  +(stationComplete(s.key)?'<span class="station-stamp">集滿章</span>':"")
  +'<span class="station-dot" aria-hidden="true"><span class=\"station-emoji\">'+s.emoji+'</span></span>'
  +'<span class="station-name">'+esc(s.name)+"</span>"
  +'<span class="station-unit">'+esc(s.unit)+"</span>"
  +'<span class="station-progress">'+doneCount(s.key)+" / "+(deck[s.key]||[]).length+" 張</span></button>").join("");
 $("#allStamps").innerHTML=allComplete()?'<div class="all-stamps">🎉 五站全部集滿章！狗狗康復了，這樣的生活好快樂！</div>':"";
}
function selectStation(key){stationKey=key;currentCardId=null;renderAll();}
function goStation(key){selectStation(key);document.getElementById("cards").scrollIntoView({behavior:"smooth"});}
function openCard(key,cardId){stationKey=key;currentCardId=cardId;flipKey++;renderAll();
 setTimeout(()=>document.getElementById("deck").scrollIntoView({behavior:"smooth",block:"start"}),50);}
function renderDeck(){
 const s=station(),cards=stationCards(),cur=cards.find(c=>c.id===currentCardId)||null;
 let cardHtml;
 if(cur){
  const di=s.cultureQs.indexOf(cur.discuss);
  cardHtml='<article class="task-card flip" key="'+esc(cur.id)+"-"+flipKey+'">'
   +(done.includes(cur.id)?'<span class="done-badge">已完成 ✓</span>':"")
   +'<span class="card-type'+(cur.type==="聾人文化"?" culture":"")+'">'+esc(cur.type)+"</span>"
   +"<h3>"+esc(cur.title)+"</h3>"
   +(cur.type==="聾人文化"&&cur.discuss
     ?'<div class="discuss-box"><span class="discuss-tag">🌈 這張卡要回答課本「問題與討論」'+(di>=0?"第 "+(di+1)+" 題":"")+"</span>"
      +'<p class="discuss-q">'+esc(cur.discuss)+"</p>"
      +'<p class="discuss-src">課本〈'+esc(s.cultureTopic)+"〉："+esc(s.cultureText)+"</p></div>":"")
   +'<p class="body">'+esc(cur.body)+"</p>"
   +(cur.gloss&&!hideGloss?'<div class="gloss"><p class="g">'+esc(glossSep(cur.gloss))+"</p>"
      +(cur.trans&&!hideTrans?'<p class="t">'+esc(cur.trans)+"</p>":"")+"</div>":"")
   +(cur.hint?'<p class="hint-line">💡 '+esc(cur.hint)+"</p>":"")
   +"</article>";
 }else{
  cardHtml='<article class="task-card" style="text-align:center"><span class="card-type">準備好了嗎</span>'
   +"<h3>"+esc(s.name)+"這一站</h3>"
   +'<p class="body">按下面的「抽一張任務卡」，看看今天要完成什麼任務！</p></article>';
 }
 $("#deck").setAttribute("style",stStyle(s));
 $("#deck").innerHTML=
  '<div class="deck-meta"><span class="where">'+s.emoji+" "+esc(s.unit)+"・"+esc(s.name)+'</span>'
  +'<span class="count">已完成 '+doneCount(s.key)+" / "+cards.length+" 張</span></div>"
  +'<p class="sec-desc" style="margin-top:4px">本站詞彙：'+esc(s.vocab)+"｜聾人文化："+esc(s.cultureTopic)+"</p>"
  +cardHtml
  +'<div class="deck-actions"><button type="button" class="mbtn station" onclick="drawCard()">🎴 抽一張任務卡</button>'
  +(cur?'<button type="button" class="mbtn'+(done.includes(cur.id)?" ghost":"")+'" onclick="toggleDone()">'
        +(done.includes(cur.id)?"取消完成":"✓ 完成任務，蓋章！")+"</button>":"")
  +"</div>"
  +'<div class="toggle-row">'
  +'<button type="button" class="u1-switch" role="switch" aria-checked="'+(!hideTrans)+'" aria-label="中文翻譯顯示開關，目前'+(hideTrans?"隱藏":"顯示")+'" onclick="hideTrans=!hideTrans;renderDeck();renderScript()"><span class="u1-sw-lab">中文</span><span class="u1-sw-track" aria-hidden="true"><span class="u1-sw-knob"></span></span><span class="u1-sw-state">'+(hideTrans?"隱藏":"顯示")+'</span></button>'
  +'<button type="button" class="u1-switch" role="switch" aria-checked="'+(!hideGloss)+'" aria-label="手語句子顯示開關，目前'+(hideGloss?"隱藏":"顯示")+'" onclick="hideGloss=!hideGloss;renderDeck()"><span class="u1-sw-lab">手語</span><span class="u1-sw-track" aria-hidden="true"><span class="u1-sw-knob"></span></span><span class="u1-sw-state">'+(hideGloss?"隱藏":"顯示")+'</span></button></div>'
  +'<div class="card-chips" aria-label="本站全部任務卡">'
  +cards.map(c=>'<button type="button" class="card-chip'+(c.id===currentCardId?" current":"")+(done.includes(c.id)?" done":"")
     +'" aria-label="打開任務卡 '+esc(c.title)+'" onclick="pickCard(\''+esc(c.id)+'\')">'
     +(c.type==="聾人文化"?"🌈 ":c.type==="手語表達"?"🤲 ":"🎭 ")+esc(c.title)+"</button>").join("")
  +"</div>";
 $("#deckTools").innerHTML=
  '<button type="button" class="mbtn ghost small" onclick="resetStamps()">🔄 重置集章（新的一課）</button>'
  +'<button type="button" class="mbtn ghost small edit-switch" role="switch" aria-checked="'+(editingDeck?"true":"false")
   +'" aria-label="編輯任務卡開關，目前'+(editingDeck?"編輯中":"未編輯")
   +'" onclick="'+(editingDeck?"cancelEditDeck()":"startEditDeck()")+'">'+editSwitchHtml("編輯任務卡",editingDeck)+'</button>'
  +(editingDeck
    ?'<button type="button" class="mbtn small" onclick="saveDeckDraft()">💾 保存卡組</button>'
     +'<button type="button" class="mbtn danger small" onclick="restoreDefaultDeck()">還原預設卡組</button>'
    :'');
 renderDeckEditor();
}
function pickCard(id){currentCardId=id;flipKey++;renderDeck();}
function drawCard(){
 const cards=stationCards(),drawn=drawnIds[stationKey]||[];
 let pool=cards.filter(c=>!drawn.includes(c.id)),nextDrawn=drawn;
 if(!pool.length){pool=cards;nextDrawn=[];notice("這一站的卡都抽過了，重新洗牌再抽！");}
 else notice("");
 const pick=shuffle(pool)[0];if(!pick)return;
 drawnIds[stationKey]=[...nextDrawn,pick.id];
 currentCardId=pick.id;flipKey++;renderDeck();
}
function toggleDone(){
 const cur=stationCards().find(c=>c.id===currentCardId);if(!cur)return;
 if(done.includes(cur.id)){done=done.filter(id=>id!==cur.id);saveJson(LS_STAMPS,done);renderAll();return;}
 done=[...done,cur.id];saveJson(LS_STAMPS,done);
 confetti();
 if(allComplete()){notice("🎉 五站全部集滿章！狗狗從生病到康復的旅程完成了！");setTimeout(confetti,900);}
 else if(stationComplete(stationKey))notice("🏅 「"+station().name+"」這一站集滿章了，前往下一站吧！");
 else notice("任務完成，蓋章！");
 renderAll();
}
function resetStamps(){done=[];saveJson(LS_STAMPS,done);drawnIds={};currentCardId=null;
 notice("集章進度已重置，新的一課開始！");renderAll();}
/* 教師編輯卡組（雲端保存＋教室分流） */
function startEditDeck(){deckDraft=JSON.parse(JSON.stringify(deck));editingDeck=true;renderDeck();}
function cancelEditDeck(){editingDeck=false;deckDraft=null;renderDeck();}
function saveDeckDraft(){if(!deckDraft)return;deck=normDeck(deckDraft)||defaultDeck();deckDraft=null;editingDeck=false;
 deckDeleted=!deckIsEdited();renderAll();saveDeckCloud("任務卡組");}
function restoreDefaultDeck(){if(!confirmRestore("任務卡組"))return false;deck=defaultDeck();deckDeleted=true;
 deckDraft=null;editingDeck=false;renderAll();saveDeckCloud("已還原成預設任務卡組");}
function draftCard(key,idx,field,val){if(deckDraft&&deckDraft[key]&&deckDraft[key][idx]){
 if(val==="")delete deckDraft[key][idx][field];else deckDraft[key][idx][field]=val;
 if(field==="type")renderDeckEditor();}}
function addDraftCard(key){deckDraft[key].push({id:"custom-"+Date.now(),type:"情境任務",title:"新任務卡",body:"在這裡寫任務內容……"});renderDeckEditor();}
function removeDraftCard(key,idx){deckDraft[key].splice(idx,1);renderDeckEditor();}
function renderDeckEditor(){
 const box=$("#deckEditor");
 if(!editingDeck||!deckDraft){box.innerHTML="";return;}
 box.innerHTML='<div class="meditor"><h3>✏️ 編輯任務卡組</h3>'
  +STATIONS.map(s=>'<div style="margin-bottom:18px"><h3 style="font-size:16px">'+s.emoji+" "+esc(s.unit)+"・"+esc(s.name)+"</h3>"
   +(deckDraft[s.key]||[]).map((c,idx)=>
     '<div class="edit-card"><div class="row">'
     +'<div class="mfield" style="flex:0 1 150px"><label>卡片類型</label><select onchange="draftCard(\''+s.key+"',"+idx+',\'type\',this.value)">'
     +["情境任務","手語表達","聾人文化"].map(t=>'<option value="'+t+'"'+(c.type===t?" selected":"")+">"+t+"</option>").join("")+"</select></div>"
     +'<div class="mfield"><label>標題</label><input value="'+esc(c.title)+'" oninput="draftCard(\''+s.key+"',"+idx+',\'title\',this.value)"></div>'
     +'<button type="button" class="mbtn danger small" aria-label="刪除任務卡 '+esc(c.title)+'" onclick="removeDraftCard(\''+s.key+"',"+idx+')">刪除</button></div>'
     +'<div class="row" style="margin-top:8px"><div class="mfield"><label>任務內容</label><textarea oninput="draftCard(\''+s.key+"',"+idx+',\'body\',this.value)">'+esc(c.body)+"</textarea></div></div>"
     +(c.type==="聾人文化"?'<div class="row" style="margin-top:8px"><div class="mfield"><label>這張卡要回答的課本「問題與討論」題目</label><input value="'+esc(c.discuss||"")+'" oninput="draftCard(\''+s.key+"',"+idx+',\'discuss\',this.value)"></div></div>':"")
     +'<div class="row" style="margin-top:8px">'
     +'<div class="mfield"><label>手語句子（gloss，可留空）</label><input value="'+esc(c.gloss||"")+'" oninput="draftCard(\''+s.key+"',"+idx+',\'gloss\',this.value)"></div>'
     +'<div class="mfield"><label>中文翻譯（可留空）</label><input value="'+esc(c.trans||"")+'" oninput="draftCard(\''+s.key+"',"+idx+',\'trans\',this.value)"></div>'
     +'<div class="mfield"><label>提示（可留空）</label><input value="'+esc(c.hint||"")+'" oninput="draftCard(\''+s.key+"',"+idx+',\'hint\',this.value)"></div>'
     +"</div></div>").join("")
   +'<button type="button" class="mbtn ghost small" onclick="addDraftCard(\''+s.key+'\')">＋ 在「'+esc(s.name)+'」新增一張卡</button></div>').join("")
  +"</div>";
}
/* ---------- 綜合大挑戰劇本 ---------- */
const ROLE_COLORS={"主角":"#d3c2f0","家人":"#a98fd8","醫生":"#7c5cbf"};
const ROLE_BG={"主角":"#f5f1fd","家人":"#efe9fb","醫生":"#e6dbfa"};

let editingCats=false,missionTs=0,cloudTimer=null;
const DEFAULT_CATS=JSON.parse(JSON.stringify(SCRIPT_CATS));
function validMissionCats(c){return Array.isArray(c)&&c.length===DEFAULT_CATS.length&&c.every((x,i)=>x&&x.key===DEFAULT_CATS[i].key&&typeof x.title==="string"&&x.title.trim()&&Array.isArray(x.options)&&x.options.length>0&&x.options.every(o=>o&&typeof o.label==="string"&&o.label.trim()&&typeof o.g==="string"&&typeof o.t==="string"));}
function missionCatsEdited(){return JSON.stringify(SCRIPT_CATS)!==JSON.stringify(DEFAULT_CATS);}
function missionPayload(){return {sel:sel,lines:lines,cats:SCRIPT_CATS,ts:missionTs};}
function setCatStatus(t){const e=document.querySelector("#catSaveStatus");if(e)e.textContent=t;const m=document.querySelector("#catMark");if(m)m.textContent=(editingCats&&missionCatsEdited())?"（詞彙已修改）":"";}
function saveMissionCloud(){clearTimeout(cloudTimer);setCatStatus("保存到雲端中…");
 cloudTimer=setTimeout(async()=>{try{const r=await fetch("https://tsl-learning-5681f-default-rtdb.asia-southeast1.firebasedatabase.app/book9MissionScript"+ROOM_SUFFIX+".json",{method:"PUT",headers:{"Content-Type":"application/json"},body:JSON.stringify(missionPayload())});
  if(!r.ok)throw new Error(r.status);setCatStatus("✓ 已保存");}
  catch(_){setCatStatus("已保存（本機，雲端失敗，連上網路後再改一次就會同步）");}},600);}
async function loadMissionCloud(){try{const d=await roomCloudData("https://tsl-learning-5681f-default-rtdb.asia-southeast1.firebasedatabase.app/book9MissionScript"+ROOM_SUFFIX+".json");
 if(d&&(d.ts||0)>missionTs&&validMissionCats(d.cats)){SCRIPT_CATS=d.cats;missionTs=d.ts||0;
  if(d.sel)sel=d.sel;if(Array.isArray(d.lines)&&d.lines.length)lines=d.lines;
  SCRIPT_CATS.forEach(c=>{if(sel[c.key]!=null)sel[c.key]=Math.max(0,Math.min(c.options.length-1,sel[c.key]|0));});
  try{localStorage.setItem("book9-mission-script"+ROOM_SUFFIX,JSON.stringify(missionPayload()));}catch(_){}
  if(typeof renderCats==="function")renderCats();renderScript();if(editingCats)renderCatEditM();setCatStatus("已載入雲端詞彙 ✓");}
 else if(missionTs>0)saveMissionCloud();}catch(_){}}
function toggleCatEditM(){editingCats=!editingCats;const _mm=document.querySelector("#catMark");if(_mm)_mm.textContent=(editingCats&&missionCatsEdited())?"（詞彙已修改）":"";setEditSwitch(document.querySelector("#catEditBtn"),"編輯詞彙",editingCats);
 const e=document.querySelector("#catEdit");if(e)e.style.display=editingCats?"":"none";if(editingCats)renderCatEditM();}
function renderCatEditM(){const e=document.querySelector("#catEdit");if(!e)return;
 e.innerHTML=SCRIPT_CATS.map((c,i)=>'<div class="cat-box" style="margin-bottom:12px"><input value="'+esc(c.title)+'" oninput="renameMissionCat('+i+',this.value,true)" onchange="renameMissionCat('+i+',this.value)" style="font-weight:700;max-width:200px" aria-label="類別名稱"> <span class="from" style="background:'+c.color+'">'+esc(c.from)+'</span>'
 +c.options.map((o,j)=>'<div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:8px"><input value="'+esc(o.label)+'" oninput="renameMissionOpt('+i+','+j+',\'label\',this.value,true)" onchange="renameMissionOpt('+i+','+j+',\'label\',this.value)" style="max-width:150px" aria-label="按鈕文字"><input value="'+esc(o.g)+'" oninput="renameMissionOpt('+i+','+j+',\'g\',this.value,true)" onchange="renameMissionOpt('+i+','+j+',\'g\',this.value)" style="max-width:200px" aria-label="手語語序"><input value="'+esc(o.t)+'" oninput="renameMissionOpt('+i+','+j+',\'t\',this.value,true)" onchange="renameMissionOpt('+i+','+j+',\'t\',this.value)" style="max-width:200px" aria-label="中文"><button type="button" onclick="delMissionOpt('+i+','+j+')" title="刪除這個選項">✕</button></div>').join("")
 +'<div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:10px"><input id="newMissionLabel'+i+'" placeholder="新增選項文字" style="max-width:150px"><input id="newMissionG'+i+'" placeholder="手語語序（可空）" style="max-width:200px"><input id="newMissionT'+i+'" placeholder="中文（可空）" style="max-width:200px"><button type="button" onclick="addMissionOpt('+i+')">＋新增</button></div></div>').join("");}
function catFailM(m){notice(m);}
function afterMissionCatChange(msg,live){SCRIPT_CATS.forEach(c=>{if(sel[c.key]!=null)sel[c.key]=Math.max(0,Math.min(c.options.length-1,sel[c.key]|0));});
 applySelection(Object.assign({},sel));if(editingCats&&!live)renderCatEditM();setCatStatus("保存到雲端中…");if(msg)notice(msg);}
function renameMissionCat(i,v,live){const t=v.trim();if(!t){if(!live)catFailM("類別名稱不能空白");return;}
 if(SCRIPT_CATS[i].title===t)return;SCRIPT_CATS[i].title=t;afterMissionCatChange("",live);}
function renameMissionOpt(i,j,f,v,live){v=v.trim();if(f==="label"){if(!v){if(!live)catFailM("選項文字不能空白");return;}
  if(v!==SCRIPT_CATS[i].options[j].label&&SCRIPT_CATS[i].options.some(o=>o.label===v)){if(!live)catFailM("這個類別已有相同選項");return;}}
 if(SCRIPT_CATS[i].options[j][f]===v)return;
 SCRIPT_CATS[i].options[j][f]=v;afterMissionCatChange("",live);}
function addMissionOpt(i){const lab=document.querySelector("#newMissionLabel"+i).value.trim();
 const g=document.querySelector("#newMissionG"+i).value.trim(),t=document.querySelector("#newMissionT"+i).value.trim();
 if(!lab)return catFailM("新增選項文字不能空白");
 if(SCRIPT_CATS[i].options.some(o=>o.label===lab))return catFailM("這個類別已有相同選項");
 SCRIPT_CATS[i].options.push({label:lab,g:g||lab,t:t||lab});afterMissionCatChange("已新增選項");}
function delMissionOpt(i,j){const c=SCRIPT_CATS[i];if(c.options.length<=1)return catFailM("每個類別至少保留一個選項");
 const cur=c.options[sel[c.key]!=null?sel[c.key]:c.def];c.options.splice(j,1);
 const idx=c.options.indexOf(cur);sel[c.key]=idx>=0?idx:Math.max(0,Math.min(c.options.length-1,c.def));afterMissionCatChange("已刪除選項");}
function resetMissionCats(){if(!confirmRestore("詞彙（綜合大挑戰劇本）"))return false;SCRIPT_CATS=JSON.parse(JSON.stringify(DEFAULT_CATS));
 SCRIPT_CATS.forEach(c=>{if(sel[c.key]!=null)sel[c.key]=Math.max(0,Math.min(c.options.length-1,sel[c.key]|0));});
 afterMissionCatChange("已還原預設詞彙");}

function buildScript(sel){
 const pick=key=>{const cat=SCRIPT_CATS.find(c=>c.key===key);
  const idx=(sel&&sel[key]!=null)?sel[key]:cat.def;return cat.options[idx]||cat.options[0];};
 const fam=pick("family"),sym=pick("symptom"),chk=pick("check"),adv=pick("advice"),
       rew=pick("reward"),cul=pick("culture"),act=pick("activity"),mood=pick("mood");
 const lines=[
  {who:"主角",g:"我 狗 身體 不對 好像，",t:"我的小狗好像身體不對勁，"},
  {who:"家人",g:"牠 "+sym.g+"，牠 生病 可能。",t:"牠"+sym.t+"，牠可能是生病了。"},
  {who:"主角",g:fam.g+" 帶 狗 去 動物醫院，我們 兩個 一起 去。",t:fam.t+"帶小狗去動物醫院，我們兩個一起去。"},
  {who:"醫生",g:"狗 我 幫（狗）"+chk.g+"。",t:"我幫小狗"+chk.t+"。"},
  {who:"家人",g:"醫生，狗 發抖，牠 緊張 很，害怕 很。",t:"醫生，小狗在發抖，牠很緊張，也很害怕。"},
  {who:"醫生",g:"我 叮嚀（你們）：「狗 "+adv.g+"，服藥 按時，病 痊癒 快 可以。」",t:"我叮嚀你們：「小狗"+adv.t+"，按時吃藥，病就會好得快。」"},
  {who:"主角",g:"回家，狗 服藥 不，怎麼辦？",t:"回到家，小狗不吃藥，該怎麼辦才好？"},
  {who:"家人",g:"狗 乖，服藥 快，吃 完，"+rew.g+" 給（牠）吃，好不好？",t:"小狗乖，快吃藥，吃完給牠吃"+rew.t+"，好不好？"},
  {who:"醫生",g:"我們 "+cul.g+"，資訊 清楚，溝通 方便。",t:"我們"+cul.t+"，資訊清楚，溝通方便。"},
  {who:"主角",g:"狗 病 痊癒，現在 吃 喝 能，（狗）跑來跑去 可以，以前 一樣。",t:"小狗的病痊癒了，現在能吃能喝，可以跑來跑去，跟以前一樣。"},
  {who:"家人",g:"狗 恢復 健康，現在 "+act.g+" 可以。",t:"小狗恢復健康了，現在可以"+act.t+"。"},
  {who:"醫生",g:"你們 照顧（牠），（牠）照顧（你們）偶爾，這 生活 "+mood.g+"！",t:"你們照顧牠，有時牠照顧你們，這樣的生活"+mood.t+"！"}];
 return lines.map((l,i)=>({id:"tpl-"+i,who:l.who,g:l.g,t:l.t,edited:false,templateIndex:i}));
}
let sel={},lines=null,editingScript=false;
(function(){const s=loadJson("book9-mission-script"+ROOM_SUFFIX);
 if(s&&validMissionCats(s.cats)){SCRIPT_CATS=s.cats;missionTs=s.ts||0;}
 if(s&&s.sel&&Array.isArray(s.lines)&&s.lines.length){sel=s.sel;lines=s.lines;}
 else lines=buildScript(sel);})();
function persistScript(){missionTs=Date.now();saveJson("book9-mission-script"+ROOM_SUFFIX,missionPayload());saveMissionCloud();}
function applySelection(nextSel){
 const tpl=buildScript(nextSel),merged=[];
 lines.forEach(line=>{
  if(line.templateIndex===null||line.templateIndex===undefined)merged.push(line);
  else{const t=tpl[line.templateIndex];if(t)merged.push(line.edited?line:Object.assign({},t,{id:line.id}));}});
 sel=nextSel;lines=merged;persistScript();renderCats();renderScript();
}
function randomScript(){const n={};SCRIPT_CATS.forEach(c=>n[c.key]=Math.floor(Math.random()*c.options.length));
 applySelection(n);notice("抽到一組新的綜合劇本！");}
function restoreScript(){if(!confirmRestore("劇本（範例版）"))return false;sel={};lines=buildScript(sel);persistScript();
 notice("劇本已還原成範例版。");renderCats();renderScript();}
function toggleScriptEdit(){editingScript=!editingScript;
 setEditSwitch($("#scriptEditBtn"),"編輯劇本",editingScript);renderScript();}
function updateLine(id,field,val){lines=lines.map(l=>l.id===id?Object.assign({},l,{[field]:val,edited:true}):l);persistScript();}
function addLine(){lines=[...lines,{id:"custom-"+Date.now(),who:"主角",g:"",t:"",edited:true,templateIndex:null}];
 persistScript();renderScript();}
function removeLine(id){lines=lines.filter(l=>l.id!==id);persistScript();renderScript();}
function renderCats(){
 $("#catGrid").innerHTML=SCRIPT_CATS.map(cat=>
  '<div class="cat-box"><h3>'+esc(cat.title)+'<span class="from" style="background:'+cat.color+'">'+esc(cat.from)+"</span></h3>"
  +'<div class="opt-row">'+cat.options.map((o,i)=>{
     const on=((sel[cat.key]!=null?sel[cat.key]:cat.def)===i);
     return '<button type="button" class="opt'+(on?" sel":"")+'" aria-pressed="'+on+'" aria-label="'+esc(cat.title)+"選"+esc(o.label)
      +'" onclick="applySelection(Object.assign({},sel,{'+cat.key+":"+i+'}))">'+esc(o.label)+"</button>";}).join("")
  +"</div></div>").join("");
}
function renderScript(){
 $("#scriptBox").innerHTML="<h3>🎬 我們的劇本</h3>"
  +lines.map(line=>'<div class="script-line" style="background:'+(ROLE_BG[line.who]||"#efe9fb")+';border-left:4px solid '+(ROLE_COLORS[line.who]||"#7c5cbf")+'">'
   +(editingScript
     ?'<select aria-label="選擇角色" onchange="updateLine(\''+line.id+'\',\'who\',this.value)">'
      +["主角","家人","醫生"].map(r=>'<option value="'+r+'"'+(line.who===r?" selected":"")+">"+r+"</option>").join("")+"</select>"
     :'<span class="role-tag" style="background:'+(ROLE_COLORS[line.who]||"#7c5cbf")+'">'+esc(line.who)+"</span>")
   +'<div class="lines">'
   +(editingScript
     ?'<input aria-label="手語句子" placeholder="手語句子（gloss）" value="'+esc(line.g)+'" oninput="updateLine(\''+line.id+'\',\'g\',this.value)">'
      +'<input aria-label="中文翻譯" placeholder="中文翻譯" value="'+esc(line.t)+'" oninput="updateLine(\''+line.id+'\',\'t\',this.value)">'
     :'<p class="g">'+esc(glossSep(line.g))+"</p>"+(!hideTrans?'<p class="t">'+esc(line.t)+"</p>":""))
   +"</div>"
   +(editingScript?'<div class="line-tools"><button type="button" class="icon-btn" aria-label="刪除這一句" onclick="removeLine(\''+line.id+'\')">✕</button></div>':"")
   +"</div>").join("")
  +(editingScript?'<button type="button" class="mbtn ghost small" style="margin-top:12px" onclick="addLine()">＋ 新增一句</button>':"");
}
/* ---------- 聾人文化總覽 ---------- */
function renderCulture(){
 $("#cultureGrid").innerHTML=STATIONS.map(s=>{
  const cc=(deck[s.key]||[]).filter(c=>c.type==="聾人文化");
  return '<article class="culture-card" style="'+stStyle(s)+'">'
   +'<span class="from">'+s.emoji+" "+esc(s.unit)+"・"+esc(s.name)+"</span>"
   +"<h3>"+esc(s.cultureTopic)+"</h3><p>"+esc(s.cultureText)+"</p>"
   +'<div class="qs"><b>問題與討論（每題一張文化任務卡）</b><ol>'
   +s.cultureQs.map((q,i)=>"<li>"+esc(q)
     +(cc[i]?'<button type="button" class="qs-card-btn" aria-label="打開討論題 '+(i+1)+" 的文化任務卡 "+esc(cc[i].title)
        +'" onclick="openCard(\''+s.key+"','"+esc(cc[i].id)+'\')">🌈 用任務卡回答這題：《'+esc(cc[i].title)+"》"
        +(done.includes(cc[i].id)?" ✓ 已完成":" →")+"</button>":"")
     +"</li>").join("")
   +"</ol></div></article>";}).join("");
}
function renderAll(){const _st=station();document.body.style.setProperty('--accent',_st.color);document.body.style.setProperty('--c1',_st.soft);renderJourney();renderDeck();renderCulture();}
renderAll();renderCats();renderScript();setCatStatus(missionCatsEdited()?"✓ 已保存":"");loadMissionCloud();loadDeckCloud();
</script></body></html>"""
    html=(html.replace("__UNITBGHEAD__",unit_bg_head("book9MissionBg"))
              .replace("__UNITBGMENU__",UNIT_BG_MENU)
              .replace("__CSS__",css)
              .replace("__HERO__",hero_uri("hero-mission.jpg"))
              .replace("__DATA_JSON__",json.dumps(MISSION_DATA,ensure_ascii=False))
              .replace("__ROOM_JS__",ROOM_JS+EDIT_SWITCH_JS))
    _mt=TAB_INJECT.replace(
            'if(scriptBox){var hint=document.createElement("p");hint.className="dlgpop-hint";\n'
            ' hint.textContent="點一句放大看，彈窗裡可直接切換上一句／下一句。";\n'
            ' scriptBox.parentNode.insertBefore(hint,scriptBox);}',
            '/* 單元1：劇本提示段已刪除（使用者打叉） */')
    _mp=('var projBtn=document.createElement("button");\n'
         'projBtn.type="button";projBtn.className="proj-btn";\n'
         'function setProj(on){\n'
         ' document.body.classList.toggle("proj-big",on);\n'
         ' projBtn.classList.toggle("on",on);\n'
         ' projBtn.textContent=on?"一般字體":"投影大字";\n'
         ' projBtn.setAttribute("aria-pressed",on?"true":"false");\n'
         ' try{localStorage.setItem("tsl-proj-big",on?"1":"0");}catch(e){}\n'
         '}\n'
         'projBtn.addEventListener("click",function(){setProj(!document.body.classList.contains("proj-big"));});\n'
         'nav.appendChild(projBtn);')
    assert _mp in _mt
    _mt=_mt.replace(_mp,'/* 單元1：投影大字已刪除（使用者決定，彈窗已可放大） */\n'
                    'document.body.classList.remove("proj-big");')
    _ms=('var projSaved=false;try{projSaved=localStorage.getItem("tsl-proj-big")==="1";}catch(e){}\n'
         'setProj(projSaved);')
    assert _ms in _mt
    _mt=_mt.replace(_ms,'/* 單元1不讀取其他頁面的投影大字保存狀態 */')
    assert "projBtn" not in _mt and "tsl-proj-big" not in _mt
    assert "點一句放大看，彈窗裡可直接切換" not in _mt
    open(os.path.join(OUT,"mission.html"),"w",encoding="utf-8").write(html.replace("</body>",_mt+unit_bg_js("book9MissionBg")+"</body>"))


if __name__=="__main__":
    for u in U: unit_page(u)
    mission(); print("done")  # index.html 為既有入口檔，重跑不覆蓋（原 portal() 未定義會當機）
