# soql-report-tester

Salesforce の SOQL レポート定義（`SoqlReport` のサブクラスを書いた `.py`）を
まとめて取得して、CSV に書き出す道具です。取得方法はレポートごとの `USE_BULK` で選ぶ
（既定は Bulk API 2.0 の `bulk_query()`。`USE_BULK = False` にすると REST API の `query()` になる）。

## 準備（初回だけ）

`認証情報の登録.bat` を実行して、認証情報（client_secret など）を登録する。

## レポートを並べる

`reports/` にレポート定義（`SoqlReport` のサブクラスを1つだけ書いた `.py`）を置く。
`.py` には実データ（SOQL・列名）が入るので git には入りません。

置いた `.py` は自動で読み込まれるので、import は書かない。`src/run.py` の `KEYS` に管理番号を並べる。

```python
KEYS: list[str] = [
    "1001",  # 例（管理番号は架空の値）
]
```

`KEYS` に無い管理番号を書くと、Salesforce に接続する前に止まって、
無い番号と `reports/` にある管理番号の一覧を表示する（`RUN_ALL` が `True` のときは `KEYS` を使わないので見ない）。

`src/run.py` の `RUN_ALL` を `True` にすると、`KEYS` を無視して `reports/` にある全レポートを実行する（管理番号の数値順）。

読み込めない `.py` が 1 つでもあると、実行が止まる。
ファイル名の先頭が `_` のファイルは読まない（雛形を置く場所として使う）。
他のレポートを `from reports.xxx import Yyy` しただけのクラスも登録しない
（そのファイルで定義したクラスだけを登録する）。
`KEY` が空のレポートや、`KEY` が重複したレポートがある場合も止まる
（どの番号のどのファイルなのかを表示する）。

## 列名と加工

`COLUMN_NAMES` に SOQL の列名と表示名の対応を書く。

```python
COLUMN_NAMES: ClassVar[dict[str, str]] = {
    "Name": "商品名",  # 例（列名・表示名は架空の値）
}
```

表示名に置き換えたあとに `transform()` が呼ばれる。`transform()` は表示名の列で扱う
（`transform()` を上書きしていないレポートでは、既定の処理がそのまま使われる）。

```python
def transform(self, table: pd.DataFrame) -> pd.DataFrame:
    """表示名の列で、CSV に書く前に加工する。"""
    return table
```

置き換えた後の表示名が重複すると、そのレポートの実行が止まる
（どの表示名にどの SOQL の列が重なったかを表示する）。

## 実行する

`python main.py` または `実行.bat` を実行する。CSV は `output/` に **クラス名.csv** で書き出され、実行のたびに上書きされる。

`REPORT_ID` があるレポートは、SOQL の件数とレポートの総件数を比べて表示する。一致しなくても CSV は書き出す。

1 つのレポートが失敗しても止まらず、残りのレポートを続けて実行し、最後に失敗した管理番号を一覧表示する。失敗したレポートは CSV を書かず、前回の CSV があれば消す。

表示は次の形。

```
ReportA[Bulk]: SOQL 12 件 / レポート 12 件（一致） → output/ReportA.csv
ReportB[REST][加工あり]: SOQL 5 件 → 加工後 3 件 / レポート 5 件（一致） → output/ReportB.csv
```

- `ReportA` はクラス名、`[Bulk]` は Bulk API 2.0 の `bulk_query()`、`[REST]` は REST API の `query()` で取ったことを表す（`USE_BULK` で選ぶ）。
- `[加工あり]` は `transform()` を上書きしているレポート。加工で件数が減ったときは `SOQL 5 件 → 加工後 3 件` のように加工後の件数も表示する。
- `SOQL 12 件` は取得した件数、`レポート 12 件（一致）` はレポートの総件数と比べた結果。比較は加工前の件数で行うので、加工で件数が減っても `レポート 5 件` のまま。`REPORT_ID` が無いときは `比較なし` と表示する。
- `→ output/ReportA.csv` は CSV を書き出した場所。

### 【未完成】の印

soql-collector が作る下書きは、SOQL を完成できなかったときに 1 行目へ `【未完成】` を付ける。
その印で始まる SOQL は、そのままでは Salesforce に問い合わせられないので、問い合わせずにそのレポートだけを失敗にする（残りのレポートは続ける）。
SOQL を完成させ、先頭の `【未完成】` の行を消すと実行できる。

### 終了コード

すべてのレポートが成功したら終了コードは 0。1 つでも失敗したら、末尾に失敗した管理番号を一覧表示して終了コード 1 で終わる。
`実行.bat` は終了コードが 0 以外のとき「[失敗] 終了コード 1」のように表示する。
