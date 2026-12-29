# かんじほりびとの同期サーバー

家族の端末で、同じキャラの続きを遊ぶためのサーバー（Cloudflare Workers + D1）。ゲーム側は `../sync.js`。

## Cloudflare に置く手順

パソコンのブラウザだけでできる。画面の名前は変わることがある。

1. **D1 を作る**: ダッシュボードの「Storage & Databases」→「D1」→ 作成。名前は `kanji-sync`、場所はアジア太平洋。
2. **表を作る**: その D1 の「Console」に、`migrations/0001_init.sql` の中身を貼って実行する。まとめて実行できないときは、`;` までを1つずつ。
3. **ID を書く**: D1 の画面に出る「Database ID」を、`wrangler.jsonc` の `database_id` に入れて、`main` に取り込む。ID は秘密ではない（IDだけでは中に入れない）。
4. **Worker を作る**: 「Workers & Pages」→ 作成 → GitHub のリポジトリを選ぶ。
   - 名前: `kanji-sync`（`wrangler.jsonc` と同じにする）
   - ルートディレクトリ: `games/kanji-battle/server`
   - デプロイコマンド: `npx wrangler deploy`
5. **管理用の鍵を入れる**: Worker の「Settings」→「Variables and Secrets」→ 追加。種類は **Secret**、名前は `ADMIN_KEY`。
   - 値は、パスワード管理アプリで作った英数字26文字以上（または `npm run make-key`）。大文字と小文字、区切りの `-` は区別しない。
   - GitHub やチャットには書かない。入れるまでは、サーバーは全部の通信を断る（`not_configured`）。
6. Worker の URL（`https://kanji-sync.〇〇.workers.dev`）をひかえる。ブラウザで開いて `{"error":"origin"}` と出れば動いている。
7. `../index.html` の CSP の `connect-src 'none'` を、`connect-src https://kanji-sync.〇〇.workers.dev` に変えて `main` に取り込む。ゲームに「たんまつを つなぐ」が出る。

鍵を忘れた・漏れたときは、`ADMIN_KEY` を入れ替える。つないだ端末はそのまま使える。漏れたときは、見覚えのない端末も外す。

## 守り方

| 起きると困ること | 対策 |
|---|---|
| 通信をのぞかれる | HTTPS だけ。鍵は URL に入れず、ヘッダーか本文で送る |
| 知らない人が読み書きする | 端末ごとの256ビットの鍵。DB にはハッシュだけを置く |
| 知らない人が端末を登録する | 管理用の鍵か、登録済みの端末が出した数字がいる |
| つなぐ数字の総当たり | 8けた、5分、1回限り。10分にIPごと10回、全体で50回まで |
| 古い記録や不具合で上書きする | 版番号がちがえば断る。履歴は直近20回と、その日の最初と最後を30日 |
| まちがえて消す | 30日は戻せる |
| DB への命令のまぎれこませ（SQLインジェクション） | 値は全部 `bind` で渡す |
| 記録へのプログラムのまぎれこませ（XSS） | `src/shape.js` に書いた項目・型・文字だけを通し、ほかは断る。どの項目にも `<` `>` `"` `'` `&` は入らない。受け取る側のゲームでも、同じ検査、表示のときの無害化、CSP をかける |
| ほかのサイトからの呼び出し | `Origin` がゲームのものだけ。ブラウザ以外には効かない補助 |
| 海外からの通信 | 日本以外は断る。VPN で通れるので補助 |
| 筆跡をこわされる | 前の日までの状態を7日残す |
| 端末をなくす | その端末の鍵だけを消す（管理用の鍵がいる）。そこからつないだ端末も一覧に出るので、一緒に外す |

守れないこと: 登録済みの端末を使える人は、家族のキャラを全部読み書きできる。大量の通信を送られると、その日の無料枠がなくなり、同期が止まることがある（端末の中の記録で遊べる）。

## 筆跡をもどす手順

画面からは戻せない。D1 の「Console」で、キャラのID（`-` なし）と日を入れて実行する。

```
SELECT day, length(data) FROM ink_versions WHERE id = 'K7M4QX';
UPDATE ink SET rev = rev + 1, data = (SELECT data FROM ink_versions WHERE id = 'K7M4QX' AND day = 20816) WHERE id = 'K7M4QX';
```

## API

どれも `/v1` から始まる。`register` と `pair/claim` のほかは、`Authorization: Bearer 端末の鍵` がいる。失敗は `{error}`。

| 呼び方 | 内容 |
|---|---|
| `POST register` `{adminKey, name}` | 端末を登録 → `{deviceId, name, token}` |
| `POST pair/new` | つなぐ数字を出す → `{code, link, expiresAt}`（`link` は QR 用。URL の `#` のあとに置く） |
| `POST pair/claim` `{code}` か `{link}`、`name` | 端末を登録 |
| `GET devices`、`DELETE devices/:id` | 端末の一覧、外す（ほかの端末は `X-Admin-Key` がいる） |
| `GET chars` | 一覧（`chars` と、消して30日以内の `deleted`） |
| `GET chars/:id?rev=` | 記録。版が同じなら `{same:true}` |
| `PUT chars/:id` `{base, op, tried, fmt, wrote, origin, data}` | 保存。新しいキャラは `base:0`。ずれていれば409 |
| `DELETE chars/:id`、`POST chars/:id/undelete` | 全部の端末から消す、戻す |
| `GET chars/:id/history`、`…/history/:rev` | 履歴の一覧、中身 |
| `GET`・`PUT chars/:id/ink` | 筆跡。送った分を足し合わせる（変わった字だけでよい） |

- キャラのIDは6文字（`0 O 1 I L` は使わない）。画面には `K7M-4QX` のように区切って出す。秘密ではない。
- `op` は送るたびに新しくする番号。`tried` は、`base` のあとに送って返事が来なかった `op`。
- 200 で `stale:true` が返ったら、もう届いていて、ほかの端末が先へ進んでいる。取り込みなおす。

## 通す記録の形

`src/shape.js` に全部書いてある。ゲームが保存する項目を増やしたら、ここにも足す。足し忘れると、その記録は `{"error":"invalid","field":"data.dig.〇〇"}` で断られ、同期が止まる（端末の中の記録は残る）。
足し忘れは `python3 ../dev/check_sync_shape.py` で分かる（自動プレイの記録を全部、検査に通す。約4分）。

名前に使えるのは、文字、数字、絵文字、`ー・〜～!！?？。、…♪☆★♡♥_.-` と空白。

## 開発

```
npm install
npm test        # 本物と同じ仕組みの Workers と D1 を手元で動かして確かめる
npm run test:game   # ゲームとつないで、2台の端末で遊ぶ通しのテスト（Playwright がいる）
npm run check   # 公開はせず、組み立てられるかだけ見る
```

表を変えるときは `migrations/` にファイルを足し、D1 の Console で実行する。
