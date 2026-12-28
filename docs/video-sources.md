# 評估影片來源

評估用影片共 83 部，取自 Pexels、Pixabay、Coverr、Mixkit 四個免費素材網站。影片只在本機評估，不公開原檔與產生的版本。例外是[展示案例與操作錄影](../datasets/demo_showcase/README.md)及[速度比較影片](speed-comparison.md)，畫面中有「水岸步道」、「吊橋行人」與「觸控夜燈」，只放在小組的雲端資料夾供組員下載（W0110、W0115）。

| 影片 | 部數 | 資料夾 | 第一輪 | 第二輪（CR-009） |
| --- | --- | --- | --- | --- |
| 第一批 | 43 | `datasets/original` | 10 部調參、33 部測試 | 全部調參 |
| 第二輪測試集 | 40 | `datasets/original_test_ready` | 不使用 | 全部測試 |

## 報告與簡報可用的寫法

> 評估影片取自 Pexels、Pixabay、Coverr 與 Mixkit，經剪輯與轉檔後，用於課程研究。

## 網站

| 網站 | 網址 | 授權名稱 | 第一批 | 第二輪測試集 | 合計 |
| --- | --- | --- | --- | --- | --- |
| Pexels | https://www.pexels.com/ | Pexels License | 27 | 17 | 44 |
| Pixabay | https://pixabay.com/ | Pixabay Content License | 9 | 16 | 25 |
| Coverr | https://coverr.co/ | Coverr License | 3 | 7 | 10 |
| Mixkit | https://mixkit.co/ | Mixkit Stock Video Free License | 4 | 0 | 4 |

## 影片處理方式

每部影片做過的處理寫在下方清單的「處理」欄，秒數依下載時的原檔計算。83 部都改過檔名；處理時沒有調色、加字幕或改變影片內容的順序，也沒有刻意變速。

| 影片 | 剪輯或轉檔 | 只重新封裝 | 未剪輯，只改檔名 |
| --- | --- | --- | --- |
| 第一批 43 部 | 18 | 2 | 23 |
| 第二輪測試集 40 部 | 40 | 0 | 0 |

- 重新轉檔：以 FFmpeg 轉成 H.264（libx264、crf 16、yuv420p）、固定幀率的 MP4，並去除聲音。
- 縮小：第二輪測試集的長邊最多 1920 像素；第一批只縮小有註明的影片。
- 去除重複影格：有些原檔在上架前轉過幀率，會固定夾入相同的影格，看起來像畫面凍結。去除後改用對應的幀率，播放速度不變；公園拋接球只去除 7 格，幀率維持 29.97 FPS，播放約快 1%。
- 重新封裝：只整理檔案結構，畫面資料不變。
- 刪幀與凍結版本由測試資料產生器另外製作，不屬於這裡的處理。

## 第一批逐部清單（43 部）

第一輪分為調參與測試，第二輪全部用於調參。

| 項目 | 影片 | 處理 | 網站 | 作者 | 網址 |
| --- | --- | --- | --- | --- | --- |
| 自然靜止 | 側身伸展停住 | 未剪輯，只改檔名 | Pexels | KoolShooters | https://www.pexels.com/video/person-stretching-6246150/ |
| 自然靜止 | 單腳平衡 | 未剪輯，只改檔名 | Pexels | Polina（@polina-kovaleva） | https://www.pexels.com/video/woman-performing-eka-pada-pranamasana-6019950/ |
| 自然靜止 | 手放開鋼球 | 取 0～25 秒；重新轉檔 | Pexels | Engin Akyurt | https://www.pexels.com/video/a-ball-moving-after-releasing-the-other-ball-6613345/ |
| 自然靜止 | 灰貓轉頭 | 取 3～28 秒；重新轉檔 | Pexels | Tomasz Waliszewski | https://www.pexels.com/video/curious-cat-sitting-and-looking-around-5611485/ |
| 自然靜止 | 舉手伸展 | 取 10～31 秒；重新轉檔 | Pexels | olia danilevich | https://www.pexels.com/video/person-doing-stretching-at-home-9001925/ |
| 自然靜止 | 黑貓坐著 | 未剪輯，只改檔名 | Pexels | Phillip Dillow | https://www.pexels.com/video/a-black-cat-sitting-on-the-floor-in-front-of-a-table-9469820/ |
| 自然靜止 | 書桌前的男子 | 取 26～50 秒；HEVC 轉為 H.264，畫面轉正，3840×2160 縮為 1920×1080，幀率改為固定 30 FPS；重新轉檔 | Pixabay | jadeallencook | https://pixabay.com/videos/man-home-office-desk-computer-137910/ |
| 自然靜止 | 雪鴞轉頭 | 未剪輯，只改檔名 | Pixabay | NickyPe | https://pixabay.com/videos/snowy-owl-owl-bird-raptor-wildlife-81032/ |
| 自然靜止 | 室內瑜伽 | 取 0～17.5 秒；去掉之後重播開頭的部分；重新轉檔 | Pixabay | RainMeditateHub | https://pixabay.com/videos/woman-workout-stretching-yoga-293082/ |
| 緩慢移動 | 側彎伸展 | 未剪輯，只改檔名 | Pexels | olia danilevich | https://www.pexels.com/video/person-exercising-at-home-9001923/ |
| 緩慢移動 | 模特兒擺姿勢 | 未剪輯，只改檔名 | Pexels | Mikhail Nilov | https://www.pexels.com/video/a-female-model-posing-for-the-camera-8670840/ |
| 緩慢移動 | 瑜伽動作 | 未剪輯，只改檔名 | Pexels | Alexy Almond | https://www.pexels.com/video/footage-of-a-woman-doing-exercise-3760969/ |
| 緩慢移動 | 看書喝咖啡 | 未剪輯，只改檔名 | Pexels | Ron Lach | https://www.pexels.com/video/a-man-drinking-a-coffee-while-reading-a-book-10568204/ |
| 緩慢移動 | 林中箱龜 | 取 6～33 秒；3840×2160 縮為 1920×1080；重新轉檔 | Pixabay | OneGod_TheFather | https://pixabay.com/videos/tortoise-reptile-wildlife-forest-186188/ |
| 緩慢移動 | 草地伸展 | 未剪輯，只改檔名 | Pixabay | gcova | https://pixabay.com/videos/woman-stretching-yoga-exercise-35009/ |
| 緩慢移動 | 木平台瑜伽 | 未剪輯，只改檔名 | Mixkit | 頁面未標示 | https://mixkit.co/free-stock-video/woman-doing-yoga-on-a-deck-1053/ |
| 緩慢移動 | 聚光燈下伸展 | 未剪輯，只改檔名 | Mixkit | 頁面未標示 | https://mixkit.co/free-stock-video/man-stretching-in-the-spotlight-1025/ |
| 快速移動 | 鏡子前跳舞 | 未剪輯，只改檔名 | Pexels | Los Muertos Crew | https://www.pexels.com/video/man-dancing-in-front-of-a-mirror-8853893/ |
| 快速移動 | 健身房波比跳 | 取 25～45 秒；重新轉檔 | Pixabay | tacofleur | https://pixabay.com/videos/burpee-exercise-fitness-workout-12963/ |
| 快速移動 | 打沙包 | 取 5 秒至結尾；去除每 5 格 1 格的重複影格；30 FPS 還原為 24 FPS；重新轉檔 | Pixabay | tixonov_valentin | https://pixabay.com/videos/man-boxing-boxer-punching-bag-65654/ |
| 行人移動 | 國外街頭 | 取 0～30 秒；補上缺少的影片索引；重新轉檔 | Pexels | 一郎 | https://www.pexels.com/zh-tw/video/29093578/ |
| 行人移動 | 廣場腳步 | 未剪輯，只改檔名 | Pexels | Pixabay（Pexels 上的帳號名稱） | https://www.pexels.com/video/people-walking-on-the-street-854621/ |
| 行人移動 | 紐約街頭 | 未剪輯，只改檔名 | Pexels | Olam Musicali | https://www.pexels.com/video/cars-passing-by-and-people-walking-at-a-street-in-new-york-3773324/ |
| 車輛移動 | 台灣街頭 | 取 10～35 秒；重新轉檔 | Pexels | Levi Wedge | https://www.pexels.com/zh-tw/video/13271103/ |
| 車輛移動 | 夜間路口 | 整段保留，只重新封裝以補上缺少的影片索引，畫面沒有重新壓縮 | Pexels | Matthias Groeneveld | https://www.pexels.com/video/nighttime-urban-street-scene-with-vehicles-passing-34964494/ |
| 車輛移動 | 林蔭大道車流 | 取 0～30 秒；重新轉檔 | Pexels | Kelly | https://www.pexels.com/video/vehicles-passing-by-5514359/ |
| 車輛移動 | 白天街道 | 整段保留，只重新封裝以補上缺少的影片索引，畫面沒有重新壓縮 | Pexels | Kelly | https://www.pexels.com/video/busy-urban-street-with-passing-cars-32535746/ |
| 物品移動 | 下棋 | 未剪輯，只改檔名 | Pexels | cottonbro studio | https://www.pexels.com/video/people-playing-chess-8427421/ |
| 物品移動 | 包裹輸送帶 | 未剪輯，只改檔名 | Pexels | Erkan Avanoğlu | https://www.pexels.com/video/packages-moving-on-a-conveyor-belt-5903898/ |
| 物品移動 | 咖啡包裝產線 | 取 35～65 秒；3840×2160 縮為 1920×1080；重新轉檔 | Pexels | Taka Soyama | https://www.pexels.com/video/packaged-goods-in-industrial-line-6444196/ |
| 物品移動 | 風吹書頁 | 未剪輯，只改檔名 | Pexels | Stefanie Jockschat | https://www.pexels.com/zh-tw/video/14117894/ |
| 燈光變化 | 走廊 | 取 0～30 秒；重新轉檔 | Pexels | Matthias Groeneveld | https://www.pexels.com/zh-tw/video/14388666/ |
| 燈光變化 | 夜店跳舞 | 取 0～30 秒；3840×2160 縮為 1920×1080；重新轉檔 | Pixabay | lumosajans | https://pixabay.com/videos/nightclub-party-dancing-dancer-86256/ |
| 燈光變化 | 變色燈下跳舞 | 未剪輯，只改檔名 | Mixkit | 頁面未標示 | https://mixkit.co/free-stock-video/man-dancing-under-changing-lights-1240/ |
| 燈光變化 | 面具男子跳舞 | 未剪輯，只改檔名 | Mixkit | 頁面未標示 | https://mixkit.co/free-stock-video/two-man-with-masks-dancing-with-party-light-42205/ |
| 輕微晃動 | 沙發上的男子 | 未剪輯，只改檔名 | Pexels | Tima Miroshnichenko | https://www.pexels.com/video/worried-man-sitting-on-a-couch-5330444/ |
| 輕微晃動 | 船板 | 取 0～19 秒；補上缺少的影片索引；重新轉檔 | Pexels | Klaus Ertel | https://www.pexels.com/zh-tw/video/36835692/ |
| 輕微晃動 | 車站人群 | 未剪輯，只改檔名 | Pexels | Jyoti Rai | https://www.pexels.com/video/people-in-train-station-12899783/ |
| 輕微晃動 | 飯店走廊 | 未剪輯，只改檔名 | Pexels | cottonbro studio | https://www.pexels.com/zh-tw/video/5371660/ |
| 輕微晃動 | 早餐桌上的貓 | 取 2～23 秒；重新轉檔 | Coverr | 頁面未標示 | https://coverr.co/videos/cat-at-the-breakfast-table-hng084z6j3 |
| 輕微晃動 | 舞步特寫 | 取 0～16 秒；重新轉檔 | Pixabay | reussyannick | https://pixabay.com/videos/dance-footwork-dancer-step-6888/ |
| 輕微晃動 | 炭筆畫樹 | 整段保留；去除每 2 格 1 格的重複影格；59.94 FPS 改為 29.97 FPS；重新轉檔 | Coverr | 頁面未標示 | https://coverr.co/videos/charcoal-drawing-of-a-tree-j7znxlsnvt |
| 輕微晃動 | 老人畫肖像 | 未剪輯，只改檔名 | Coverr | 頁面未標示 | https://coverr.co/videos/old-man-drawing-a-portrait-57jpysk4aj |

## 第二輪測試集逐部清單（40 部）

**這 40 部是第二輪測試集**，只用於第二輪測試，不參與任何一輪調參，也沒有用於第一輪。8 類各 5 部，2026-12-24 下載，檔名對應 `datasets/original_test_ready`。

| 項目 | 影片 | 處理 | 網站 | 作者 | 網址 |
| --- | --- | --- | --- | --- | --- |
| 自然靜止 | 沙灘幽靈蟹 | 取 0～16 秒；重新轉檔 | Pexels | Soumen Ghosh | https://www.pexels.com/video/sand-crab-horned-ghost-crab-25851632/ |
| 自然靜止 | 岩石上的灰松鼠 | 取 55～79 秒；10 位元色彩轉為 8 位元；3840×2160 縮為 1920×1080；重新轉檔 | Pixabay | MountainDweller | https://pixabay.com/videos/squirrel-gray-squirrel-eating-186029/ |
| 自然靜止 | 木桌上的花栗鼠 | 取 1～25 秒；3840×2160 縮為 1920×1080；重新轉檔 | Pixabay | YanaHD | https://pixabay.com/videos/chipmunk-squirrel-rodent-wildlife-211588/ |
| 自然靜止 | 白狗看掃地機 | 取 0～26 秒；重新轉檔 | Coverr | 頁面未標示 | https://coverr.co/videos/a-dog-fascinated-by-a-robot-vacuum-cleaner-in-the-living-room-doscyaysbq |
| 自然靜止 | 按下掃地機按鈕 | 整段保留；重新轉檔 | Coverr | 頁面未標示 | https://coverr.co/videos/person-pressing-the-clean-button-on-a-robot-vacuum-cleaner-8s1hcenf7m |
| 緩慢移動 | 廣場太極 | 取 4～30 秒；3840×2160 縮為 1920×1080；重新轉檔 | Pexels | Travel with Lenses | https://www.pexels.com/video/dynamic-tai-chi-routine-outdoors-in-urban-setting-32116072/ |
| 緩慢移動 | 塔式起重機 | 取 30～60 秒；重新轉檔 | Pixabay | rodrigokrz | https://pixabay.com/videos/tower-crane-construction-120697/ |
| 緩慢移動 | 手工拉坯 | 取 18～38 秒；3840×2160 縮為 1920×1080；重新轉檔 | Pexels | khanhhoangminh | https://www.pexels.com/video/woman-making-a-clay-pot-using-a-pottery-wheel-12690263/ |
| 緩慢移動 | 樹懶爬樹 | 取 14～30 秒；避開前 14 秒鏡頭飄移的部分；重新轉檔 | Pexels | Steven HAuse | https://www.pexels.com/video/a-sloth-climbing-down-from-a-tree-13899315/ |
| 緩慢移動 | 水族箱的魚 | 取 0～20 秒；重新轉檔 | Coverr | 頁面未標示 | https://coverr.co/videos/fish-tank-b7rtp00gd7 |
| 快速移動 | 戶外太鼓隊 | 取 2～30 秒；去除每 5 格 1 格的重複影格，29.97 FPS 還原為 23.98 FPS；重新轉檔 | Pixabay | 3632036 | https://pixabay.com/videos/taiko-drum-drumming-performance-30538/ |
| 快速移動 | 拍打非洲鼓 | 取 0～20 秒；重新轉檔 | Pexels | Thirdman | https://www.pexels.com/video/close-up-footage-of-a-man-playing-djembe-6956079/ |
| 快速移動 | 海邊火把雜耍 | 整段保留；3840×2160 縮為 1920×1080；重新轉檔 | Pexels | LayG Traveller | https://www.pexels.com/video/a-man-is-performing-fire-juggling-on-the-beach-20200553/ |
| 快速移動 | 公園拋接球 | 取 4～22 秒；去除 7 格重複影格（約每 79 格 1 格）；重新轉檔 | Pexels | Pablo Levy | https://www.pexels.com/video/a-man-joggling-in-the-park-6257217/ |
| 快速移動 | 戶外跳繩 | 整段保留；重新轉檔 | Pixabay | u_s8oj2deh0l | https://pixabay.com/videos/man-jump-rope-skipping-jumping-191124/ |
| 燈光變化 | 舞台鼓手 | 整段保留；3840×2160 縮為 1920×1080；重新轉檔 | Pexels | Artem Podrez | https://www.pexels.com/video/a-man-playing-drums-6274264/ |
| 燈光變化 | 工廠焊接火花 | 取 3.5～19.2 秒；重新轉檔 | Pexels | Pawel Film | https://www.pexels.com/video/a-person-welding-steel-in-the-workshop-4159862/ |
| 燈光變化 | 鋼管電焊 | 取 0～25 秒；原檔有 3 處單格重複，間隔不固定，保留原樣；重新轉檔 | Pixabay | ArturLuczka | https://pixabay.com/videos/tig-welding-welder-stainless-steel-15475/ |
| 燈光變化 | 舞台電腦燈 | 取 0～20 秒；重新轉檔 | Pexels | VK science & fact | https://www.pexels.com/video/close-up-of-robotic-moving-lights-12748107/ |
| 燈光變化 | 觸控夜燈 | 整段保留；重新轉檔 | Coverr | 頁面未標示 | https://coverr.co/videos/touch-lamp-tlxcxdbmcx |
| 行人移動 | 商場手扶梯 | 取 5～21 秒；避開 21 秒處鏡頭被碰到的畫面；重新轉檔 | Pixabay | Joshuamiranda | https://pixabay.com/videos/shopping-center-escalator-person-31873/ |
| 行人移動 | 機場航廈 | 取 0～17.5 秒；重新轉檔 | Pixabay | Expatsiam | https://pixabay.com/videos/airport-terminal-bangkok-thailand-30872/ |
| 行人移動 | 雪坡人群 | 取 0～28 秒；3840×2160 縮為 1920×1080；重新轉檔 | Pexels | Tien Nguyen | https://www.pexels.com/video/people-are-walking-on-the-snow-covered-hill-20048065/ |
| 行人移動 | 水岸步道 | 取 1～20 秒；重新轉檔 | Pixabay | drgbzt | https://pixabay.com/videos/promenade-pedestrian-crowd-62217/ |
| 行人移動 | 吊橋行人 | 取 2～25 秒；3840×2160 縮為 1920×1080；重新轉檔 | Pixabay | alexborodai | https://pixabay.com/videos/pedestrian-bridge-bridge-pedestrian-84974/ |
| 車輛移動 | 貨運列車 | 取 3～30 秒；重新轉檔 | Pexels | Olavi Anttila | https://www.pexels.com/video/cargo-train-passing-by-street-12961794/ |
| 車輛移動 | 平交道電車 | 取 4～21 秒；2224×1080 縮為 1920×932；重新轉檔 | Pixabay | Heztherock | https://pixabay.com/videos/train-commuter-train-railway-48590/ |
| 車輛移動 | 林間火車頭 | 取 0～19 秒；去除 93 格重複影格（約每 6 格 1 格），29.97 FPS 還原為 25 FPS；1920×3412 縮為 1080×1920；重新轉檔 | Coverr | 頁面未標示 | https://coverr.co/videos/train-in-the-woods-ptpwxux1s5 |
| 車輛移動 | 橋上藍色電車 | 取 0～15.2 秒；3840×2160 縮為 1920×1080；重新轉檔 | Pexels | SHOX ART | https://www.pexels.com/video/modern-tram-crossing-urban-bridge-in-cityscape-30458379/ |
| 車輛移動 | 貨櫃場跨載機 | 取 28～52 秒；HEVC 轉為 H.264；3840×2160 縮為 1920×1080；重新轉檔 | Pixabay | postcardtrip | https://pixabay.com/videos/shipping-container-container-yard-29021/ |
| 物品移動 | 3D列印機 | 取 0～30 秒；3840×2160 縮為 1920×1080；重新轉檔 | Pexels | Ming Z | https://www.pexels.com/video/a-3d-printing-machine-9821805/ |
| 物品移動 | 汽車廠機械手臂 | 取 0.8～17.5 秒；剪掉開頭影格時間不連續的部分，改為固定 60 FPS；3840×2160 縮為 1920×1080；重新轉檔 | Pexels | Dmitry Romanoff | https://www.pexels.com/video/robotic-assembly-line-in-car-manufacturing-plant-41511132/ |
| 物品移動 | 撞球開球 | 取 0～17 秒；重新轉檔 | Pixabay | MurrrPhoto | https://pixabay.com/videos/billiards-pool-pool-table-165080/ |
| 物品移動 | 老式車床 | 取 10～36 秒；重新轉檔 | Pixabay | mickhenson | https://pixabay.com/videos/lathe-machine-tool-engineering-109642/ |
| 物品移動 | 旋轉木馬 | 取 0～17.3 秒；剪掉結尾鏡頭不穩的部分；重新轉檔 | Coverr | 頁面未標示 | https://coverr.co/videos/carrousel-near-eiffel-tower-in-paris-tyv37nagbp |
| 輕微晃動 | 切酸種麵包 | 取 1～29 秒；重新轉檔 | Coverr | 頁面未標示 | https://coverr.co/videos/cutting-homemade-bread-ow29h2oakv |
| 輕微晃動 | 油炸甜點攤 | 取 5～21 秒；重新轉檔 | Pixabay | veeroo18 | https://pixabay.com/videos/jalebi-india-dessert-street-food-71522/ |
| 輕微晃動 | 戶外小提琴 | 取 0～20 秒；重新轉檔 | Pixabay | u_56iquk4hey | https://pixabay.com/videos/woman-violinist-violin-bow-225546/ |
| 輕微晃動 | 狐獴張望 | 整段保留；2160×3840 縮為 1080×1920；重新轉檔 | Pexels | Joolsmagools | https://www.pexels.com/video/vigilant-meerkat-standing-watchful-37784239/ |
| 輕微晃動 | 黃狗等零食 | 取 1～21 秒；重新轉檔 | Pexels | Ali Alcántara | https://www.pexels.com/video/a-yellow-dog-sitting-on-the-floor-with-its-mouth-open-17029738/ |

「頁面未標示」表示該網站的影片頁沒有寫作者。
