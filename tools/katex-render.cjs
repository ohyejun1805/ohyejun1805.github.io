// stdin: JSON [[tex, display], ...]  ->  stdout: JSON [html, ...]
// 빌드 때만 실행한다. 게시된 페이지는 이 결과 HTML과 katex.min.css만 쓴다.
const katex = require("katex");
let buf = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => (buf += c));
process.stdin.on("end", () => {
  const items = JSON.parse(buf);
  const out = items.map(([tex, display]) => {
    try {
      return katex.renderToString(tex, { displayMode: display, throwOnError: false, output: "html", strict: "ignore" });
    } catch (e) {
      return null;
    }
  });
  process.stdout.write(JSON.stringify(out));
});
