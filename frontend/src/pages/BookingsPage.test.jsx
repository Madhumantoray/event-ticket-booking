import {cleanup,fireEvent,render,screen,waitFor} from "@testing-library/react";
import {afterEach,describe,expect,it,vi} from "vitest";
import BookingsPage from "./BookingsPage";
import {api} from "../api";

vi.mock("../api",()=>({api:vi.fn()}));
afterEach(()=>{cleanup();vi.clearAllMocks();});

describe("My tickets cancellation availability",()=>{
 it("does not offer cancellation after the event has started",async()=>{
  api.mockResolvedValueOnce([{id:1,event_id:9,event_starts_at:"2020-01-01T10:00:00Z",tickets:1,total_price:"100.00",booked_at:"2020-01-01T09:00:00Z",status:"confirmed"}]);
  render(<BookingsPage/>);
  expect(await screen.findByText("confirmed")).toBeInTheDocument();
  expect(screen.queryByRole("button",{name:"Cancel"})).not.toBeInTheDocument();
 });
 it("offers cancellation for a confirmed future booking",async()=>{
  api.mockResolvedValueOnce([{id:2,event_id:10,event_starts_at:"2099-01-01T10:00:00Z",tickets:2,total_price:"200.00",booked_at:"2026-01-01T09:00:00Z",status:"confirmed"}]);
  render(<BookingsPage/>);
  expect(await screen.findByRole("button",{name:"Cancel"})).toBeInTheDocument();
 });
});
