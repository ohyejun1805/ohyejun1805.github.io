---
title: Python: 기초, 자료형, 제어문
kind: 강의, 학습 묶음
source: 
project: 
project_id: 
group: 
order: 20
summary: Python 기본 자료형, 조건문, 반복문을 정리한 학습 노트입니다.
---
## python

1장. 파이썬?

- 느리지만 간결함
- NumPy : C라이브러리를 python에서 쓸 수 있도록 래핑한 것. (수치 연산 프로그래밍)

---

(1) 컴파일 언어 vs 인터프리터 언어

컴파일 언어 : C언어에서 작성한 코드 컴파일 해서 0과 1 존재하는 걸로 바꾸고, 컴퓨터한테 바로 해서 실행속도가 빠름.

인터프리터 언어 : python 코딩하면 인터프리터 언어로 한줄 한줄 바꿔서 실행해서 속도가 느린거임.

(2) 단축키

주석 다는 법 : ctrl + ?

run : ctrl + F5

## chapter 2 - 파이썬 프로그래밍 기초, 자료형

## chapter 2-(1)

chapter 2. 프로그래밍 기초, 자료형 (1) - 숫자형, 문자열, 리스트

## 연산자, 문자열

- 숫자형

c언어랑 다르게 타입 지정이 불필요함.

a=1 ↔ int a = 1;

그리고 print(a)하면 출력, print(type(a))하면 a의 타입이 출력되는거임.

- 연산자

x**y → x의 y 제곱

x%3 → x를 3으로 나눴을 때 ‘나머지’

x//3 → 3으로 나눴을 때 몫

- 문자열에 따옴표 추가법

a= ‘ I’m hungry ‘ 하면 안되고 ‘ I\’m hungry.’ 이런 식으로 역슬래시 사용함.

- 줄바꿈 역시 \n 임.

근데 ‘’’작은 따옴표 3개나 “””큰 따옴표 3개 연결해서 적으면,

두 줄인데 \n 안적어도 하나의 문자열로 인식해줌.

ex)

```python
multiline="""
... Life is too short
... You need python
... """
```

```python
multiline='''
... Life is too short
... You need python
... '''
```

- 문자열 곱셈

문자열 과 문자열은 곱할 수 없음

문자열과 숫자를 곱할 수 있음.

print(”=” * 50) → 하면 = 50개 출력

- 문자열 길이

len(a) c언어랑 똑같음.

- 문자열 배열

a= “Life is too short, you need Python”

print(a[3])하면 배웠던 것처럼 0번부터 시작이라 a[3]은 e임. e가 출력됨.

print(a[-1])하면 뒤에서부터. n이 출력됨.

- 문자열 슬라이싱

a= “Life is too short, you need Python”

a[0:4] 0번째 ‘이상’부터 4번째 ‘미만’까지 → Life로 슬라이싱 되는건고

안적으면 왼쪽은 처음부터 오른쪽은 끝까지라는 뜻임.

a[ :4] 이면 처음부터 4번째까지

a[4: ] 이면 4번째부터 마지막까지

a[ : : 2 ] 간격 2칸씩 뛰어가면서 출력하는거

→ Lf stoso 이런식~

a[ : : -1 ] 뒤에서부터 차례대로 출력

→ nohtyP ~~~~ 이런식

- 문자열 포매팅

문자열 틀은 그대로 가져가고,  정수나 일부 문자열만 바꿔치기 하고 싶을 때

a= “I eat %d apples.” % 3 하면 3을 %d에다가 대입하는거임

↔ c언어 : printf(”i eat %d apples.”,3); 이런식으로 했었는데 좀 다르네요

a= “I eat %s apples.” % “five” 하면 five를 %s에다가 대입하는거임

숫자 값을 나타내는 변수로 대입

```python
number = 3
"I eat %d apples." % number
'I eat 3 apples.'
```

2개 이상의 변수도 대입 가능

```python
number = 10
day = "three"
"I ate %d apples. so I was sick for %s days." % (number, day)
'I ate 10 apples. so I was sick for three days.'
```

- 문자열 포맷 코드

%s : 문자열

%c : 문자 1개

%d : 정수

%f : 부동소수

%o : 8진수

%x : 16진수

%% : 문자 % 자체

- format 함수를 통한 포맷팅

문자열 바로 대입

```python
"I eat {0} apples".format("five")
'I eat five apples'
```

변수 2개 이상 값 넣기

```python
number = 10
day = "three"
"I ate {0} apples. so I was sick for {1} days.".format(number, day)
'I ate 10 apples. so I was sick for three days.'
```

이름으로 넣기

```python
"I ate {number} apples. so I was sick for {day} days.".format(number=10, day=3)
'I ate 10 apples. so I was sick for 3 days.'
```

- 정렬

왼쪽 정렬　　　　　　　　　오른쪽 정렬　　　　　　　　　가운데 정렬

```python
"{0:<10}".format("hi")
'hi        '
```

```python
"{0:>10}".format("hi")
'        hi'
```

```python
"{0:^10}".format("hi")
'    hi
```

- 소수점 표현

```python
y = 3.42134234
"{0:0.4f}".format(y)
'3.4213'
```

- f 문자열 포맷팅 *********************

그냥 문자열 앞에 f. 붙이고 문자열 적으면 알아서 변수가 들어감.

```python
name = '홍길동'
age = 30
f'나의 이름은 {name}입니다. 나이는 {age}입니다.'
'나의 이름은 홍길동입니다. 나이는 30입니다.'
```

- 문자 개수 세기

```python
a = "hobby"
a.count('b')
2 → 2가 출력 나오는거임. b의 개수 세서
```

- 위치 알려주기 (find)

```python
a = "Python is the best choice"
a.find('b')
14
a.find('k')
-1 → 없는 문자 find 하면 -1 내뱉는거 c언어랑 툴 똑같음.
```

- 문자열 삽입하는건 - join

```python
",".join('abcd')
'a,b,c,d'
```

```python
",".join(['a', 'b', 'c', 'd'])
'a,b,c,d'
```

- 대문자 소문자 바꾸는거

```python
a = "hi"
a.upper()
'HI'
```

```python
a = "HI"
a.lower()
'hi'
```

- 공백 지우기

a= “  hi  “

a.rstrip() 하면 오른쪽 공백만 지워짐.

a.lstrip() 하면 왼쪽 공백만 지워짐.

a.strip() 하면 공백 다 지워짐.

- 문자열 바꾸기

```python
a = "Life is too short"
a.replace("Life", "Your leg")
'Your leg is too short'
```

- 문자열 나누기

```python
a = "Life is too short"
a.split()
['Life', 'is', 'too', 'short']
b = "a:b:c:d"
b.split(':') → split() 안에 괄호에 내가 나누고 싶은 문자 ‘ : ‘ 이렇게 집어넣어줘야됨.
['a', 'b', 'c', 'd']
```

## 리스트

- 리스트 (mutable : 값을 변형 가능한 자료형임)

c언어 배열이랑 흡사한 개념이라고 보임.

좀 다른 차이점이 있으면, 배열은 만약에 정수형 배열이면 정수밖에 못담는데

list는 모든 타입 다 들어갈 수 있음.

e = [ 1 , 2 , ‘Life’ , ‘is’ ] → 이런 식으로 근데 데이터 적으로 비효율적이긴 함.

- 리스트 안에 리스트

```python
>>> a = [1, 2, 3, ['a', 'b', 'c']]
```

인덱스가 총 0,1,2,3 총 4개임

만약에 b만 뽑고 싶으면? → print(a[3][1]) → 3리스트에서 1번쨰 인덱스 불러옴.

- 리스트의 슬라이싱

```python
a = [1, 2, 3, 4, 5]
a[0:2]
[1, 2]
```

```python
a = [1, 2, 3, 4, 5]
b = a[:2]
c = a[2:]
b
[1, 2]
c
[3, 4, 5]
```

```python
a = [1, 2, 3, ['a', 'b', 'c'], 4, 5]
a[2:5]
[3, ['a', 'b', 'c'], 4]
a[3][:2]
['a', 'b']
```

- 리스트 더하기　　　　　　　　　　　　　　　　리스트 곱셈

```python
a = [1, 2, 3]
b = [4, 5, 6]
a + b
[1, 2, 3, 4, 5, 6]
```

```python
a = [1, 2, 3]
a * 3
[1, 2, 3, 1, 2, 3, 1, 2, 3]
```

- 리스트 길이 - len

```python
a = [1, 2, 3]
len(a)
3
```

- 오류를 범하기 쉬운 list 연산

```python
a = [1, 2, 3]
a[2] + "hi" →이러면 a[2] 는 3으로 정수 타입이고, hi 는 문자열이므로 연산 오류.
```

해결법

```python
str(a[2]) + "hi" → str(a[2])으로 정수 타입 변수를 str으로 변환
'3hi'
```

- 리스트값 수정

```python
a = [1, 2, 3]
a[2] = 4
a
[1, 2, 4]
```

- 리스트값 삭제 - del

```python
a = [1, 2, 3]
del a[1]
a
[1, 3]
```

- 리스트 관련 함수 ********************************************

(1)  append 함수 - c랑 유사

```python
a = [1, 2, 3]
a.append(4)
a
[1, 2, 3, 4]
```

```python
a.append([5, 6])
a
[1, 2, 3, 4, [5, 6]]
```

왼쪽처럼 단순 정수만 추가할 수도 있고, 오른쪽처럼 리스트 또 추가할 수도 있음.

(2) sort 함수

```python
a = [1, 4, 3, 2]
a.sort()
a
[1, 2, 3, 4]
```

```python
a = ['a', 'c', 'b']
a.sort()
a
['a', 'b', 'c']
```

정수도 되고, 문자도 되고, 문자는 아스키코드 낮은 순서대로인듯. 오름차순

(3) reverse

```python
a = ['a', 'c', 'b']
a.reverse()
a
['b', 'c', 'a']
```

만약에, 내림차순으로 하고 싶으면?  sort 하고 reverse 때리면 되지

(4) index

```python
a = [1, 2, 3]
a.index(3)
2
a.index(1)
0
```

3이 있는 index 2번째를 출력하는거임

근데 만약에 없는 정수 a.index(0) 이런거 하면 오류남.

(5) insert - 삽입 함수.

```python
a = [1, 2, 3]
a.insert(0, 4)
a
[4, 1, 2, 3]
```

```python
a.insert(3, 5)
a
[4, 1, 2, 5, 3]
```

0번째 index에 4 insert　　　　　　　　　3번째 index에 5 insert

(6) remove 함수

```python
a = [1, 2, 3, 1, 2, 3]
a.remove(3)
a
[1, 2, 1, 2, 3]
```

가장 먼저 있는 3을 제거, 만약에 뒤에 있는 3만 제거하고 싶으면, reverse() 하고, remove(3) 하고, reverse() 하면 뒤에 있는 3만 제거되는거에요 :)

(7) pop 끄집어내는거

```python
a = [1, 2, 3]
a.pop()
3
a
[1, 2]
```

```python
a = [1, 2, 3]
a.pop(1)
2
a
[1, 3]
```

a.pop() 하면 뒤에 있는거 끄집어내는거고, 이거는 print(a.pop()) 해도 값이 3으로 출력됨.

오른쪽 처럼 a.pop(1) 하면 1번째 인덱스 값을 pop 함.

pop이라는게 무슨 값을 뱉어내는 구조니까, 뭐 예를 들어, 처음에 append 를 출력하면 append는 집어넣는 함수이기 때문에 print 해도 어떤 값이 출력이 안됨.

(8)  변수 x 개수 세기 - count

```python
a = [1, 2, 3, 1]
a.count(1)
2
```

1이 list 안에 몇개 존재하는지 세는 함수입니다.

(9) x 리스트 추가하는 거 - extend

```python
a = [1, 2, 3]
a.extend([4, 5])
a
[1, 2, 3, 4, 5]
b = [6, 7]
a.extend(b)
a
[1, 2, 3, 4, 5, 6, 7]
```

extend 안에는 list 만이 올 수 있고, a리스트에다가 x 리스트 추가해주는 함수이다.

a += [4,5] 랑 완벽히 동일한 구조.

## chapter 2-(2)

파이썬 프로그래밍의 기초, 자료형(2) - 튜플, 딕셔너리, 집합, 불

## 튜플

튜플은 리스트랑 거의 같이 서랍장 같은 개념인데, 리스트는 각각 값을 변경하는데 자유로웠던 것에 비해

튜플은 서랍장을 다 자물쇠로 잠근 듯한 느낌임. 값 변경이 불가능!!!

b = (1,2,3) 소괄호로 나타냄. () ↔ 리스트는 대괄호

괄호가 없어도 tuple로 취급되긴함.

가장 큰 특징이 변경 불가능하다는 것!

그러면 가능한게 뭐가 있지?

- 인덱싱

```python
t1 = (1, 2, 'a', 'b')
t1[0]
1
t1[3]
'b'
```

- 슬라이싱

```python
t1 = (1, 2, 'a', 'b')
t1[1:]
(2, 'a', 'b')
```

- 튜플 더하기, 곱하기

```python
t1 = (1, 2, 'a', 'b')
t2 = (3, 4)
t3 = t1 + t2
t3
(1, 2, 'a', 'b', 3, 4)
```

```python
t2 = (3, 4)
t3 = t2 * 3
t3
(3, 4, 3, 4, 3, 4)
```

변형 안된다고 하지 않았어요? → 맞다, 변형하는게 아니고 더하고 곱하는거는

그저 새로운 토플을 만드는 개념이기 때문에 덧셈과 곱셈은 성립함을 알 수 있다.

- 튜플 길이 구하기

```python
t1 = (1, 2, 'a', 'b')
len(t1)
4
```

## 딕셔너리

사전이라는 뜻임. key가 되는 단어라는 값이 있고, value 라는 설명이 있는 느낌임.

c언어 map 이랑 비슷한 거라네요.

이름표가 있는 사물함 느낌이라고 생각하면 됨.

= 연관 배열, = 해시(HASH)

dictionary는 { } 이거 씀.

```python
{Key1: Value1, Key2: Value2, Key3: Value3, ...}
```

이런식의 형태를 지녔다. key와 value가 각각 하나씩 묶여있는 형태

- 딕셔너리 예

```python
>>> dic = {'name': 'pey', 'phone': '010-9999-1234', 'birth': '1118'}
```

- 딕셔너리 쌍 추가

```python
a = {1: 'a'}
a[2] = 'b'
a
{1: 'a', 2: 'b'}
```

```python
a['name'] = 'pey'
a
{1: 'a', 2: 'b', 'name': 'pey'}
```

```python
a[3] = [1, 2, 3]
a
{1: 'a', 2: 'b', 'name': 'pey', 3: [1, 2, 3]}
```

이렇게 새로운 key와 value 쌍을 추가할 수 있음.

- 딕셔너리 요소 삭제

```python
del a[1]
a
{1: 'a', 2: 'b', 'name': 'pey', 3: [1, 2, 3]}
```

- 딕셔너리 key를 통해서 value 값 얻기

```python
grade = {'pey': 10, 'julliet': 99}
grade['pey']
10
grade['julliet']
99
```

```python
dic = {'name':'pey', 'phone':'010-9999-1234', 'birth': '1118'}
dic['name']
'pey'
dic['phone']
'010-9999-1234'
dic['birth']
'1118'
```

가장 잘 보여주는 예이다.

- 딕셔너리 만들 때 주의사항

```python
a = {1:'a', 1:'b'}
a
{1: 'b'} → 같은 키 값을 가지게 되면 1개의 key를 제외하고는 무시하게 된다. 중복되지 않도록 한다.
```

- 주의사항 2 ****************************

```python
>>> a = {[1,2] : 'hi'}
Traceback (most recent call last):
  File "<stdin>", line 1,
in <module>
TypeError: unhashable type: 'list'
```

주의해야 할 점은 key 값이 mutable이냐, immutable이냐이다. 변하는 값이냐 변하지 않는 값이냐 인데,

key 값은 immutable한 자료형 만이 들어갈 수 있다. 위의 예시처럼 mutable 한 list 자료형이 key 값으로 들어가면 오류가 발생한다. 튜플은 immutable하므로 key 값이 될 수 있다.

- 딕셔너리 관련 함수

(1) keys

```python
a = {'name': 'pey', 'phone': '010-9999-1234', 'birth': '1118'}
a.keys()
dict_keys(['name', 'phone', 'birth'])
```

a.keys 는 key들만 list로 묶이는 함수이다.

```python
list(a.keys())
['name', 'phone', 'birth']
```

dict_keys를 list로 만들고 싶으면 list(a.keys())로 하면 된다.

(2)  values 함수

```python
a.values()
dict_values(['pey', '010-9999-1234', '1118'])
```

value 값들 리스트 만들어주는 함수

(3) items 함수 : key랑 value 값 쌍으로 얻기

```python
a.items()
dict_items([('name', 'pey'), ('phone', '010-9999-1234'), ('birth', '1118')])
```

(4) clear 함수 : 그냥 다 지우는 거

```python
a.clear()
a
{}
```

(5) get 함수 : key로 value 값 얻기

```python
a = {'name': 'pey', 'phone': '010-9999-1234', 'birth': '1118'}
a.get('name')
'pey'
a.get('phone')
'010-9999-1234'
```

사실 a[’pey’]랑 a.get(’pey’)랑 동일한 역할을 하지만, 차이점은 없는 key값을 불렀을 때 나타난다.

a[’nokey’]는 없는 key nokey를 부르면 에러가 나지만

a.get(’nokey’)를 부르면 none 이 나온다.

```python
a = {'name':'pey', 'phone':'010-9999-1234', 'birth': '1118'}
a.get('nokey')
None
```

```python
a.get('nokey', '정보없음')
'정보없음'
```

위와 같이 nokey 옆에 ‘정보없음’을 붙이면 존재하지 않는 key의 경우 디폴트값으로 ‘정보없음’을 설정할 수 있다.

(6) in 함수 - key가 딕셔너리 안에 존재하는지 조사하는 함수

```python
>>> a = {'name':'pey', 'phone':'010-9999-1234', 'birth': '1118'}
>>> 'name' in a
True
>>> 'email' in a
False
```

안에 있으면 true, 없으면 false

(7) pop 함수

```python
a = {'name':'pey', 'phone':'010-9999-1234', 'birth': '1118'}
phone = a.pop('phone')
phone
'010-9999-1234'
a
{'name': 'pey', 'birth': '1118'}
```

```python
email = a.pop('email', '정보없음')
email
'정보없음'
```

pop함수도 email이라는 key가 없으면 ‘정보없음’을 출력하는 디폴트 값을 설정할 수 있음.

## 집합(set)

그냥 수학 시간에 배우는 집합이랑 똑같은 개념입니다.

- set 자료형은 어떻게 만들까?

```python
s1 = set([1, 2, 3])
s1
{1, 2, 3}
```

set 괄호 안에 list를 입력하여 만들거나

```python
s2 = set("Hello")
s2
{'e', 'H', 'l', 'o'}
```

문자열을 입력하여 만들 수 있는데, 보이는 것과 같이 l이 중복되니까 l이 하나만 들어갑니다.

```python
s3 = {1, 2, 3}
s3
{1, 2, 3}
s4 = {'a', 'b', 'c'}
s4
{'a', 'c', 'b'}
```

이거 말고도, 중괄호 {}로 집합 자료형을 직접 만들 수도 있다.

- 집합 자료형의 특징

중복을 허용하지 않습니다.

순서가 없다.

순서가 없다는 뜻은 인덱싱의 개념이 존재하지 않는다는 뜻이다.

list나 tuple은 순서가 존재하기 때문에 인덱싱을 통해 값을 얻을 수 있지만, 집합 자료형은 순서가 없기 때문에 인덱싱을 통해 자료값을 얻어낼 수 없다.

```python
s1 = set([1, 2, 3])
l1 = list(s1)
l1
[1, 2, 3]
l1[0]
1
t1 = tuple(s1)
t1
(1, 2, 3)
t1[0]
1
```

만약 집합 자료형을 인덱싱 하기 위해서는 set 집합 자료형은 list나 tuple로 바꾸면 인덱싱 할 수 있다.

- 교집합, 합집합, 차집합 구하기

```python
s1 = set([1, 2, 3, 4, 5, 6])
s2 = set([4, 5, 6, 7, 8, 9])
```

(1) 교집합

```python
s1 & s2
{4, 5, 6}
```

```python
s1.intersection(s2)
{4, 5, 6}
```

교집합은 &를 써도 되고, s1.intersection(s2) 이런 식으로 사용해도 된다.

(2) 합집합

```python
s1 | s2
{1, 2, 3, 4, 5, 6, 7, 8, 9}
```

```python
s1.union(s2)
{1, 2, 3, 4, 5, 6, 7, 8, 9}
```

(3) 차집합

```python
s1 - s2
{1, 2, 3}
s2 - s1
{8, 9, 7}
```

```python
s1.difference(s2)
{1, 2, 3}
s2.difference(s1)
{8, 9, 7}
```

- 집합 관련 함수

(1)  add 함수 - 함수값 하나를 추가하고 싶을 때, ↔약간 list append랑 비슷한 느낌임.

```python
s1 = set([1, 2, 3])
s1.add(4)
s1
{1, 2, 3, 4}
```

(2) update 함수 - 값 여러개 추가하고 싶을 때

```python
s1 = set([1, 2, 3])
s1.update([4, 5, 6])
s1
{1, 2, 3, 4, 5, 6}
```

(3) remove 함수 - 특정값 제거하기

```python
s1 = set([1, 2, 3])
s1.remove(2)
s1
{1, 3}
```

(4) discard 함수 - 특정값 제거하기

```python
s1 = set([1, 2, 3])
s1.discard(2)
s1
{1, 3}
s1.discard(4)  # 없는 값이어도 오류가 발생하지 않음
s1
{1, 3}
```

(5) clear 함수 - 모든 값 제거하기

```python
s1 = set([1, 2, 3])
s1.clear()
s1
set()
```

## 불

불 자료형은 알다시피 True, False로만 이루어져 있는 것임. Boolean에서 따온거고, 사람 이름이라네 대수 수학자인듯.

- 불 자료형

```python
a = True
b = False
```

무조건 True, False 앞에 대문자로 써야됨.

- 자료형의 참과 거짓

자료형마다 참과 거짓을 표현하는 기준이 존재합니다.

[이미지: 값 / 참 or 거짓 표 — `"python"` 참, `""` 거짓, `[1, 2, 3]` 참, `[]` 거짓, `(1, 2, 3)` 참, `()` 거짓]

[이미지: 자료형의 참과 거짓 표 — `{'a': 1}` 참, `{}` 거짓, `1` 참, `0` 거짓, `None` 거짓]
이런식으로 튜플이나 리스트나 딕셔너리 같은 것들은 안에 아무것도 없으면 거짓으로 나타난다.

- 예시

```python
>>> a = [1, 2, 3, 4]
>>> while a:
...     print(a.pop())
...
4
3
2
1
```

이런건 뭐냐면, a라는 list를 while a 즉 a가 [] 빈 리스트가 되어서 False가 될때까지 pop하라는 뜻이겠죠.

- 불 연산

```python
bool('python')
True
```

```python
bool('')
False
```

```python
bool([1, 2, 3])
True
bool([])
False
bool(0)
False
bool(3)
True
```

- 불 연산을 통해서 논리 연산자가 가능합니다 - 디논에서 배운듯.

  and 연산자　　　　　　　　　or 연산자　　　　　　　　　not 연산자

```python
True and True
True
True and False
False
False and True
False
False and False
False
```

```python
True or True
True
True or False
True
False or True
True
False or False
False
```

```python
not True
False
not False
True
not 1
False
not 0
True
```

## 자료형의 값을 저장하는 공간, 변수

주소값과 변수에 대한 이야기입니다.

- 변수?

```python
a = 1
b = "python"
c = [1, 2, 3]
```

a,b,c 이런 게 다 변수입니다.

c언어나 java는 변수의 type을 정해줘야되는데, python은 type을 스스로 판단하여 지정하기 때문에 더 편리하다.

- 변수 지정하는 규칙

```py
# 올바른 변수명 예시
name = "홍길동"
age = 25
user_name = "gildong"
userName = "gildong"  # 카멜 케이스
_private = "비공개"
count1 = 10

# 잘못된 변수명 예시
# 1name = "홍길동"    # 숫자로 시작 (오류)
# user-name = "홍길동"  # 하이픈 사용 (오류)
# if = 10             # 예약어 사용 (오류)
```

오류가 발생하는 경우는 변수명에 숫자가 처음 오던가, 아니면 - 하이픈이 들어가던가, 아니면 예약어를 사용한다던가 임.

False, None, True, and, as, assert, break, class, continue, def,  
del, elif, else, except, finally, for, from, global, if, import,  
in, is, lambda, nonlocal, not, or, pass, raise, return, try,  
while, with, yield

예약어들임.

- 변수란

```python
a = [1, 2, 3]
id(a)
4303029896
```

뭔가 주소값이 저장되어 있는 구조입니다.

포인터처럼 가리키고 있는거지

그래서,

```python
a = [1, 2, 3]
b = a
```

```python
id(a)
4303029896
id(b)
4303029896
```

이렇게 되어 있으면 둘이 같은 주소값을 가리키게 됨.

```python
a[1] = 4
a
[1, 4, 3]
b
[1, 4, 3]
```

그래서 이렇게 a[1] 값을 바꾸면, b도 같이 바뀜.

→ 해결방법은??

- [:] 이용하기 슬라이싱

```python
a = [1, 2, 3]
b = a[:]
a[1] = 4
a
[1, 4, 3]
b
[1, 2, 3]
```

이것처럼 슬라이싱을 이용한다.

b= a[:] 이거는 list 처음부터 끝까지 새로 만들어서 b에 넣는거임. 그래서 a[1] 바꿔도, b값을 못바꾸게 되어있습니다.

- 변수를 만드는 방법

```python
>>> a, b = ('python', 'life')
>>> (a, b) = 'python', 'life’
```

이렇게 튜플로 묶어서 만들어도 되고,

```python
>>> [a, b] = ['python', 'life']
```

이렇게 리스트로 해서 만들어도 되고

```python
>>> a = b = 'python’
```

여러 개의변수에 같은 value 를 넣어줄 수도 있다.

- 두값을 바꾸는 거

```python
a = 3
b = 5
a, b = b, a
a
5
b
3
```

c언어에서는 두 값을 change 하려면 임시 변수 temp 같은 거 새로 지정해서 a값을 temp에 넣고 b를 a에 넣고, b에다 temp 넣어서 바꿨는데

파이썬은 이렇게 간편하게 값 교체가 가능함!

## chapter 3 - 프로그램 구조를 쌓는다

## 조건문, 반복문

파이썬은 들여쓰기 강제!

- if 문 : 그냥 c언어에서 배운 틀 거의 일치함. 몇가지 빼고,

- if 문 기본구조

```python
if 조건문:
    수행할_문장1
    수행할_문장2
...
else:
    수행할_문장A
    수행할_문장B
...
```

들여쓰기가 굉장히 중요한데, 보통 tab이나, 스페이스바 4번으로 합니다. 근데 이거 둘 중 하나로 개발자들끼리 통일하는게 좋습니다.

파이썬에서는 이 들여쓰기가 굉장히 중요해서 들여쓰기 안하면 그냥 조건문 블럭을 벗어나버림. 이거 주의해야될듯

- 조건문 다음에 콜론 : 이거 절대 잊지말자

- in, not in

[이미지: in / not in 비교표 — x in 리스트, x not in 리스트, x in 튜플, x not in 튜플, x in 문자열, x not in 문자열]
무언가 value 값이 리스트나 튜플이나 문자열 안에 존재하냐? 이걸 하고 싶을 때 in이나 not in 사용

리스트와 문자열 예가 아래와 같다.

```python
1 in [1, 2, 3]
True
1 not in [1, 2, 3]
False
```

```python
'a' in ('a', 'b', 'c')
True
'j' not in 'python'
True
```

- 만약 조건문에 아무 일도 하지 않게 설정하고 싶으면?

```python
pocket = ['paper', 'money', 'cellphone']
if 'money' in pocket:
...     pass
... else:
...     print("카드를 꺼내라")
...
```

pass 라는 걸 이용하면 되겠다!

- 다양한 조건을 사용하고 싶을땐 - elif ↔ c언어 else if 를 줄인 느낌

```python
pocket = ['paper', 'cellphone']
card = True
if 'money' in pocket:
...      print("택시를 타고가라")
... elif card:
...      print("택시를 타고가라")
... else:
...      print("걸어가라")
...
택시를 타고가라
```

- 비교 연산자 연쇄 사용

```python
x = 5
1 < x < 10    # x가 1보다 크고 10보다 작은가?
True
10 <= x <= 20  # x가 10 이상 20 이하인가?
False
```

이거 c언어에서는 안됐었는데 여기서는 되네?

- 조건부 표현식

```python
score = 85
if score >= 60:
...     result = "합격"
... else:
...     result = "불합격"
...
print(result)
합격
```

```python
score = 85
result = "합격" if score >= 60 else "불합격"
print(result)
합격
```

왼쪽 구조를 result = “합격” 이렇게 실행시키고 싶은 구문 먼저 표현하고 그다음에 점수 60점 이상일 때, 하고 그 다음에 else 아닐때 불합격으로 해라 해서 한줄로 만들수도 있다는거
