import { describe, expect, it } from "vitest";
import { parseNodes } from "../src/core";

const mikiUrl = process.env.MIKI_SOURCE_URL;

describe.runIf(Boolean(mikiUrl))("真实订阅来源", () => {
  it("分析 MIKI ，不输出订阅凭据", async () => {
    const response = await fetch(mikiUrl!, {
      headers: { "User-Agent": "Clash.Meta", Accept: "*/*" },
    });
    expect(response.ok).toBe(true);
    const miki = await parseNodes(await response.text(), "miki");

    const summary = (nodes: Awaited<ReturnType<typeof parseNodes>>) => ({
      count: nodes.length,
      protocols: [...new Set(nodes.map((node) => node.protocol))].sort(),
      regions: [...new Set(nodes.map((node) => node.region).filter(Boolean))].sort(),
    });

    console.log(JSON.stringify({ miki: summary(miki) }));

    expect(miki.length).toBeGreaterThan(0);
    expect(new Set(miki.map((node) => node.protocol))).toEqual(new Set(["trojan", "vless"]));
  });
});
