# 배포 메모

프론트 정적 파일은 `frontend`에서 `npm run build` 후 `dist/client`다. 백엔드는 `backend/Dockerfile`로 띄운다.

배포 전에 `JWT_SECRET`, 데이터베이스 URL, `HF_TOKEN`, CORS 출처를 환경 변수로 넣는다. 로컬 compose 비밀번호를 그대로 쓰지 않는다.

배포 전 점검과 배포 중 변경은 이 폴더에 날짜를 붙여 남긴다.
