# かんじバトルの開発用の道具

ゲームには使わない。Python 3 と、Playwright（Chromium）、Pillow が要る。物の書き出し先は `out/`（git には入れない）。

```
python3 build_preview.py          # 確認用ページ out/preview.html を作る
python3 run_all.py                # テストを全部流す
python3 run_all.py layer3 ending  # しぼって流す
python3 story_shots.py b5,c3      # 物語の画面を撮る（引数なしで全部。約5分）
python3 story_text.py out/story.txt
```

- 確認用ページは、データも入った1つのHTML。ギルドの「メニュー」に、場面へとぶボタンが付く。ボタンの中身は `preview-tools.html`。壁の字には、**自分で書いた字だけ**を使う（見本の字を混ぜない）。
- **掘り方の試作**: `python3 build_proto.py` で `out/proto.html` を作る。本体の部品に `proto.html` を足したもので、本体は変えない。A 地面を掘る、B 洞窟をつなぐ、C 坑道を進む（目の前の視点）の3つを比べる。どれにするか決まったら、片づける。
- 場面を足したら、`preview-tools.html` の「進み」の表と、「なおした ところ」の一覧も直す。
- テストは、画面を自動で押して進め、画面のエラーが出ないかを見る。見た目は、`out/` の画像を目で見て確かめる。
- 通しで見るときの見方は、設計メモの `kanji-battle/17-playtest-guide.md`。

| ファイル | 内容 |
|---|---|
| `test_first_play.py` | キャラを作って、1回掘るまで。書いた字の保存も見る |
| `test_all_jobs.py` | さがす、つくる、封印の石、しょうぶの依頼を、最後まで流す |
| `test_tutorial.py` | 1回目のチュートリアルの画面 |
| `test_diary.py` | 日記、図鑑の画面 |
| `test_hub.py` | ギルドの画面（最初、ふだん、ぬしに挑めるとき） |
| `test_layer2.py` | 2層の場面 |
| `test_layer3.py` | 3層の場面 |
| `test_layer4.py` | 4層の場面 |
| `test_layer5.py` | 5層の場面 |
| `test_layer6.py` | 6層の場面 |
| `test_ending.py` | エンディングの最初から最後までと、読みかえし、特別なエンディング |
| `test_recap.py` | 「これまでの おはなし」が出る条件と、全種類の画面 |
| `test_wall.py` | 壁に字が光る演出。字の数を変えて、見た目と動く速さを見る |
| `test_nushi.py` | ぬしの へやを、勝ち、負け、「わからない」、戦わない ぬしで通す。ボタンが画面に収まるか、次の字までの時間も見る |
| `test_book.py` | じの ほんの画面と、ページ・学年が完成したときのお祝い（二重に出ないか、はみ出さないか） |
| `test_pace.py` | 画面なしで何周も回して、最初のランプの強化と、ぬしの手前の最後の10字が、遅すぎないかを見る |
| `test_preview.py` | 確認用ページのボタンが、全部最後まで進むか |
| `test_own_ink.py` | 岩の壁に書く画面と、自分の字だけが光るか（確認用ページ） |
| `story_shots.py` | 物語の全場面を、動く絵の始まりと間もふくめて撮り、一覧の画像にする。引数で場面をしぼれる（例: b5,c3） |
| `story_text.py` | 物語の文を、全部1つのファイルに書き出す |
