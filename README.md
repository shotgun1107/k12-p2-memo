# 종이 책갈피 메모

K12 T2 재시험용 정적 서비스 `p2-memo`. 페이지에서 만드는 법과 콘텐츠 버전을 확인할 수 있다.

- `/` 책갈피 만드는 법
- `/healthz` 준비 상태 JSON
- `/version` K12가 주입한 전체 커밋 SHA

개발 VM의 저장소 루트에서 로컬 검사를 실행한다.

```sh
~/.local/bin/k12ctl --repo "$PWD" --check-config "$PWD/k12/check.json" check
```
