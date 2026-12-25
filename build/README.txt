프로이트 꿈해몽 만드는 법

1. 글을 고칩니다: build/content/
   base.json, extra28.txt   처음부터 있던 꿈 28개와 보강한 글
   new_a/b/c.txt            더한 꿈 35개
   scenes.txt               상황별 장면 20개
   articles.txt             읽을거리 15편
   terms.txt, taemong.txt   쉬운 말 풀이, 태몽 상징
   sources.txt              참고 출처 (앞의 영어 이름이 주소 뒤 # 이 됩니다)
   tags.txt                 검색어, 30초 찾기, 조합 해석에 쓰는 표시
   pairs.txt, icons.txt     조합 문장, 삽화
   static/                  소개, 편집 방침, 약관처럼 따로 쓴 쪽
2. 저장소 맨 위에서 python3 build/build.py 를 실행합니다.
3. 꿈을 더했거나 제목을 바꿨다면 node build/og.js 로 공유 이미지를 다시 만듭니다.
4. main 에 푸시하면 Vercel 이 자동으로 배포합니다.

HTML 을 직접 고치면 다음에 만들 때 사라집니다.
고친 날은 글이 바뀐 쪽만 새 날짜가 됩니다(content/dates.json).
google36f15c0e2a8cdd8a.html 과 네이버 확인 태그는 지우지 마세요.
