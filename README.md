# SimpleGames

ブラウザで遊べるミニゲーム集です。GitHub Pages で公開します。

## ゲームを追加する
1. `games/<ゲーム名>/index.html` を置く（サーバー不要で、フォルダごと置けば動くことが前提。大きなデータは `data/` に分けてよい）
2. ルートの `index.html` にカードを1つ追加する（大人向けのゲームは `adults/index.html`、試作中のゲームは `prototypes/index.html` に追加する）

## 収録ゲーム
- [ナマステ食堂](games/namaste-shokudo/) — インド料理店のタイムマネジメントゲーム（[ドキュメント](games/namaste-shokudo/README.md)）
- [銀河一のクッキー屋さん](games/ginga-cookie/) — 焼くと売るが分かれたクリッカー。商店街から日本・世界・太陽系・銀河へ全5章、スキルツリーの分かれ道と転向、転生の伝説ツリーつき（[ドキュメント](games/ginga-cookie/README.md)）
- [かんじほりびと](https://kanji-horibito.ichirizuka.workers.dev/) — 漢字を書いて地下を掘り、村を直していく書き取りの物語（旧名: かんじバトル）。1〜6年生の漢字1,026字、2人対戦つき（開発は別のリポジトリ。[引っ越し前の版](games/kanji-battle/)）

### 試作品コーナー（[prototypes/](prototypes/)）
- [ひとこと相棒](games/hitokoto-aibo/) — 英語しか通じないトランクに声をかけて進む、大人向けの発音リズムゲーム。旅の一言30個・全10ステージ、マイクで拍と強弱を判定、通信なし
- [ねじまき工房（仮）](games/nejimaki-kobo/) — 店主の留守にロボットを直して鍛える、時間制限なしの工房ゲーム。依頼、道具の購入、工房の拡張、推理。スマホ縦向き、骨組みの段階（[ドキュメント](games/nejimaki-kobo/README.md)）
- [ケンタのレストラン物語（ver2）](games/kenta-restaurant-v2/) — ナマステ食堂の改良版。工程つき調理で7か国のお店と世界大会に挑む全10ステージ（[ドキュメント](games/kenta-restaurant-v2/README.md)）
- [ケンタのカウンターキッチン](games/kenta-counter/) — ver2 を作り直したA案。タップだけで盛りつけるカウンター型、スマホ横向き対応（[ドキュメント](games/kenta-counter/README.md)）
- [ケンタのキッチンラン](games/kenta-runner/) — ver2 を作り直したB案。厨房を走り回り、タップした順に作業する段取りゲーム、スマホ縦向き対応（[ドキュメント](games/kenta-runner/README.md)）

### 大人向けコーナー（[adults/](adults/)）
- [Spotlight English](games/spotlight-english/) — 劇団員ソラがミュージカルスターを目指す英語スピーキング練習。全6章（CEFR A1〜C1）＋ビジネス／ITエンジニアのサイドモード、マイクで採点（[設計メモ](games/spotlight-english/DESIGN.md)）

