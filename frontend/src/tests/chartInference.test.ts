// Mirror of backend logic tested on the frontend types side
import { describe, it, expect } from "vitest";

// Simplified front-end version of chart type inference (for display logic tests)
function inferDisplay(chartType: string, rowCount: number) {
  if (chartType === "table" || rowCount === 0) return "table";
  return chartType;
}

describe("chart display logic", () => {
  it("shows table when chart_type is table", () => {
    expect(inferDisplay("table", 5)).toBe("table");
  });

  it("shows table when no rows", () => {
    expect(inferDisplay("bar", 0)).toBe("table");
  });

  it("passes through bar/line/pie", () => {
    expect(inferDisplay("bar", 5)).toBe("bar");
    expect(inferDisplay("line", 10)).toBe("line");
    expect(inferDisplay("pie", 3)).toBe("pie");
  });
});
