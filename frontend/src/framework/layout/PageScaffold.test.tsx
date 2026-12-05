import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { renderWithProviders } from "@/test/render";

import { PageScaffold } from "..";

describe("PageScaffold", () => {
  it("draws the header, the toolbar with its search, the banner, and the body in the glass panel", async () => {
    const onBack = vi.fn();
    const onChange = vi.fn();
    renderWithProviders(
      <PageScaffold
        title="Jobs"
        subtitle="Twelve this week"
        actions={<button>New job</button>}
        tag={<span>beta</span>}
        onBack={onBack}
        search={{ placeholder: "Search jobs", "aria-label": "Search jobs", onChange }}
        toolbar={<button>Status</button>}
        banner={<div>banner</div>}
        className="nx-ad--jobs"
        data-testid="jobs-page"
      >
        <table aria-label="the rows" />
      </PageScaffold>,
    );
    const page = screen.getByTestId("jobs-page");
    expect(page).toHaveClass("nu-fill", "nx-ad", "nx-ad--jobs");
    expect(screen.getByRole("heading", { name: /Jobs/ })).toBeInTheDocument();
    expect(screen.getByText("Twelve this week")).toBeInTheDocument();
    expect(screen.getByText("beta")).toBeInTheDocument();
    expect(screen.getByRole("search")).toContainElement(screen.getByRole("button", { name: "Status" }));
    await userEvent.type(screen.getByRole("textbox", { name: "Search jobs" }), "a");
    expect(onChange).toHaveBeenCalled();
    expect(screen.getByText("banner")).toBeInTheDocument();
    expect(screen.getByRole("table", { name: "the rows" }).parentElement).toHaveClass("nu-pane", "nu-pane--table", "nx-ad-panel");
    await userEvent.click(screen.getByRole("button", { name: /back/i }));
    expect(onBack).toHaveBeenCalled();
  });

  it("has no toolbar when there is nothing to put in it, and a plain body on request", () => {
    renderWithProviders(
      <PageScaffold title="Overview" body="plain">
        <section aria-label="cards" />
      </PageScaffold>,
    );
    expect(screen.queryByRole("search")).not.toBeInTheDocument();
    expect(screen.getByRole("region", { name: "cards" }).parentElement).toHaveClass("nx-ad");
    expect(document.querySelector(".nu-pane")).toBeNull();
  });
});
