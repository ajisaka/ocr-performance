# ocr-performance

## 変換と後処理

- XHTML/HTML/TXTを画像化: `python main.py convert input.html output.png`
- ページ分割: `--width 1200 --height 1800 --page 2`
- ルビ削除: `--strip-ruby`
- フォントサイズ指定: `--font-size 20`
- 要素削除: `--remove-selector '.ads'`
- ノイズ付与: `--noise {gaussian|salt-pepper|poisson|speckle}`

### ノイズ種類のざっくり特徴

- gaussian: 画像全体にランダムな濃淡を足す（カメラのセンサー/ISOノイズ風）
- salt-pepper: 画面に白黒の点を散らす（送信誤りや埃のような見た目）
- poisson: 光子ショットノイズに近い粒状のばらつき（明るいところで強く出る）
- speckle: 画素に比例した乗算ノイズ（フィルム粒子やざらつき感を再現）
