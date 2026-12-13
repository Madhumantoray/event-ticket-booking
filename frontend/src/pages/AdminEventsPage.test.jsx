import {describe,expect,it} from "vitest";
import {localDateTime} from "./AdminEventsPage";

describe("admin event datetime formatting",()=>{
 it("formats an ISO instant as a local datetime-local value",()=>{
  const value="2027-01-20T18:30:00+05:30";
  const expectedDate=new Date(value);
  const pad=n=>String(n).padStart(2,"0");
  const expected=`${expectedDate.getFullYear()}-${pad(expectedDate.getMonth()+1)}-${pad(expectedDate.getDate())}T${pad(expectedDate.getHours())}:${pad(expectedDate.getMinutes())}`;
  expect(localDateTime(value)).toBe(expected);
 });
});
