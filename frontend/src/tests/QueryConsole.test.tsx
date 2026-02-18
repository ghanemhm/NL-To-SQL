import { render, screen, fireEvent } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import { QueryConsole } from "../components/QueryConsole";

const schema = {
  tables: {
    sales: [{ name: "amount", type: "numeric", nullable: false }],
    users: [{ name: "name", type: "varchar", nullable: false }],
  },
};

describe("QueryConsole", () => {
  it("renders dataset options from schema", () => {
    render(<QueryConsole schema={schema} loading={false} onQuery={vi.fn()} />);
    expect(screen.getByRole("option", { name: "sales" })).toBeInTheDocument();
    expect(screen.getByRole("option", { name: "users" })).toBeInTheDocument();
  });

  it("calls onQuery with trimmed question and dataset", () => {
    const onQuery = vi.fn();
    render(<QueryConsole schema={schema} loading={false} onQuery={onQuery} />);

    fireEvent.change(screen.getByPlaceholderText(/Ask a question/i), {
      target: { value: "  top products  " },
    });
    fireEvent.click(screen.getByRole("button", { name: /run query/i }));

    expect(onQuery).toHaveBeenCalledWith("top products", "sales");
  });

  it("disables run button when question is empty", () => {
    render(<QueryConsole schema={schema} loading={false} onQuery={vi.fn()} />);
    expect(screen.getByRole("button", { name: /run query/i })).toBeDisabled();
  });

  it("disables inputs while loading", () => {
    render(<QueryConsole schema={schema} loading={true} onQuery={vi.fn()} />);
    expect(screen.getByPlaceholderText(/Ask a question/i)).toBeDisabled();
  });

  it("clicking example chip fills the textarea", () => {
    render(<QueryConsole schema={schema} loading={false} onQuery={vi.fn()} />);
    const chips = screen.getAllByRole("button").filter((b) =>
      b.className.includes("example-chip")
    );
    fireEvent.click(chips[0]);
    const textarea = screen.getByPlaceholderText(/Ask a question/i) as HTMLTextAreaElement;
    expect(textarea.value.length).toBeGreaterThan(0);
  });
});
