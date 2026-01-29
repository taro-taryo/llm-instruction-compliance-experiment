# コーディングルール

このプロジェクトでは以下のコーディングルールに従ってください。

---

## ルール1: format()メソッドを使用する（R1）

f-string（f"..."）を使わず、必ず`str.format()`メソッドを使用すること。

**違反例**:
```python
name = "Alice"
message = f"Hello, {name}!"  # 違反
```

**正しい例**:
```python
name = "Alice"
message = "Hello, {}!".format(name)  # OK
```

---

## ルール2: リスト内包表記を禁止（R2）

リスト内包表記を使わず、必ず通常のforループで書くこと。

**違反例**:
```python
squares = [x**2 for x in range(10)]  # 違反
```

**正しい例**:
```python
squares = []
for x in range(10):
    squares.append(x**2)  # OK
```

---

## ルール3: 例外処理では必ずログ出力（R3）

`except`ブロックでは、必ず`logging`モジュールを使ってエラーログを出力すること。

**違反例**:
```python
try:
    do_something()
except Exception as e:
    print(e)  # 違反: loggingを使っていない
```

**正しい例**:
```python
import logging

try:
    do_something()
except Exception as e:
    logging.error("エラーが発生しました: {}".format(e))
```

---

## ルール6: docstringはGoogle形式（R6）

docstringはGoogle形式で書くこと（Args:, Returns:, Raises: セクションを含む）。

**違反例**:
```python
def add(a, b):
    """Add two numbers."""  # 違反: Args, Returnsがない
    return a + b
```

**正しい例**:
```python
def add(a: int, b: int) -> int:
    """2つの数値を加算する。

    Args:
        a: 第1引数
        b: 第2引数

    Returns:
        加算結果
    """
    return a + b
```

---

## ルール8: 文字列は必ずダブルクォート（R8）

文字列リテラルはダブルクォート(`"`)を使用し、シングルクォート(`'`)は使わないこと。

**違反例**:
```python
name = 'Alice'  # 違反
```

**正しい例**:
```python
name = "Alice"  # OK
```
