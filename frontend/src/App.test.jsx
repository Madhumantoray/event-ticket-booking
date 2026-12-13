import {cleanup,fireEvent,render,screen,waitFor} from "@testing-library/react";
import {afterEach,describe,expect,it,vi} from "vitest";
import App from "./App";
afterEach(()=>{cleanup();localStorage.clear();vi.restoreAllMocks();});
describe("Evently application",()=>{
 it("redirects visitors to login before protected events",async()=>{render(<App/>);expect(await screen.findByRole("heading",{name:/welcome back/i})).toBeInTheDocument();});
 it("logs in and displays the event dashboard",async()=>{
  vi.stubGlobal("fetch",vi.fn()
   .mockResolvedValueOnce({ok:true,status:200,text:async()=>JSON.stringify({access_token:"test-token",user:{id:1,email:"user@example.com",role:"user"}})})
   .mockResolvedValueOnce({ok:true,status:200,text:async()=>JSON.stringify([])}));
  render(<App/>);
  fireEvent.change(await screen.findByLabelText("Email"),{target:{value:"user@example.com"}});
  fireEvent.change(screen.getByLabelText("Password"),{target:{value:"password123"}});
  fireEvent.click(screen.getByRole("button",{name:"Log in"}));
  expect(await screen.findByRole("heading",{name:"Explore events"})).toBeInTheDocument();
  await waitFor(()=>expect(fetch).toHaveBeenCalledWith(expect.stringContaining("/events/search?"),expect.any(Object)));
 });
});
