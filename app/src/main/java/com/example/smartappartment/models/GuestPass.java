package com.example.smartappartment.models;

import com.google.gson.annotations.SerializedName;

public class GuestPass {
    @SerializedName("id")
    private String id;
    @SerializedName("guest")
    private String guest;
    @SerializedName("email")
    private String email;
    @SerializedName("phone")
    private String phone;
    @SerializedName("unit")
    private String unit;
    @SerializedName("owner")
    private String owner;
    @SerializedName("from_loc")
    private String fromLoc;
    @SerializedName("gate")
    private String gate;
    @SerializedName("entryTime")
    private String entryTime;
    @SerializedName("validDate")
    private String validDate;
    @SerializedName("code")
    private String code;
    @SerializedName("status")
    private String status;
    @SerializedName("photo")
    private String photo;

    // Getters and Setters
    public String getId() { return id; }
    public void setId(String id) { this.id = id; }
    public String getGuest() { return guest; }
    public void setGuest(String guest) { this.guest = guest; }
    public String getEmail() { return email; }
    public void setEmail(String email) { this.email = email; }
    public String getPhone() { return phone; }
    public void setPhone(String phone) { this.phone = phone; }
    public String getUnit() { return unit; }
    public void setUnit(String unit) { this.unit = unit; }
    public String getOwner() { return owner; }
    public void setOwner(String owner) { this.owner = owner; }
    public String getFromLoc() { return fromLoc; }
    public void setFromLoc(String fromLoc) { this.fromLoc = fromLoc; }
    public String getGate() { return gate; }
    public void setGate(String gate) { this.gate = gate; }
    public String getEntryTime() { return entryTime; }
    public void setEntryTime(String entryTime) { this.entryTime = entryTime; }
    public String getValidDate() { return validDate; }
    public void setValidDate(String validDate) { this.validDate = validDate; }
    public String getCode() { return code; }
    public void setCode(String code) { this.code = code; }
    public String getStatus() { return status; }
    public void setStatus(String status) { this.status = status; }
    public String getPhoto() { return photo; }
    public void setPhoto(String photo) { this.photo = photo; }
}
