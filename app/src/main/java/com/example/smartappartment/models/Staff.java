package com.example.smartappartment.models;

import com.google.gson.annotations.SerializedName;

public class Staff {
    @SerializedName("id")
    private int id;
    @SerializedName("empId")
    private String empId;
    @SerializedName("passcode")
    private String passcode;
    @SerializedName("name")
    private String name;
    @SerializedName("role")
    private String role;
    @SerializedName("category")
    private String category;
    @SerializedName("inTime")
    private String inTime;
    @SerializedName("outTime")
    private String outTime;
    @SerializedName("dutyHours")
    private String dutyHours;
    @SerializedName("contact")
    private String contact;
    @SerializedName("status")
    private String status;
    @SerializedName("avatar")
    private String avatar;
    @SerializedName("date")
    private String date;

    // Getters
    public int getId() { return id; }
    public String getEmpId() { return empId; }
    public String getPasscode() { return passcode; }
    public String getName() { return name; }
    public String getRole() { return role; }
    public String getCategory() { return category; }
    public String getInTime() { return inTime; }
    public String getOutTime() { return outTime; }
    public String getDutyHours() { return dutyHours; }
    public String getContact() { return contact; }
    public String getStatus() { return status; }
    public String getAvatar() { return avatar; }
    public String getDate() { return date; }

    // Setters
    public void setId(int id) { this.id = id; }
    public void setEmpId(String empId) { this.empId = empId; }
    public void setPasscode(String passcode) { this.passcode = passcode; }
    public void setName(String name) { this.name = name; }
    public void setRole(String role) { this.role = role; }
    public void setCategory(String category) { this.category = category; }
    public void setInTime(String inTime) { this.inTime = inTime; }
    public void setOutTime(String outTime) { this.outTime = outTime; }
    public void setDutyHours(String dutyHours) { this.dutyHours = dutyHours; }
    public void setContact(String contact) { this.contact = contact; }
    public void setStatus(String status) { this.status = status; }
    public void setAvatar(String avatar) { this.avatar = avatar; }
    public void setDate(String date) { this.date = date; }
}
