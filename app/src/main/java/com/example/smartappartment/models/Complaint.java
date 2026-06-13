package com.example.smartappartment.models;

import com.google.gson.annotations.SerializedName;

public class Complaint {
    @SerializedName("id")
    private String id;
    @SerializedName("title")
    private String title;
    @SerializedName("unit")
    private String unit;
    @SerializedName("resident")
    private String resident;
    @SerializedName("category")
    private String category;
    @SerializedName("severity")
    private String severity;
    @SerializedName("date")
    private String date;
    @SerializedName("status")
    private String status;
    @SerializedName("desc")
    private String desc;
    @SerializedName("assignedStaff")
    private String assignedStaff;

    // Getters and Setters
    public String getId() { return id; }
    public void setId(String id) { this.id = id; }
    public String getTitle() { return title; }
    public void setTitle(String title) { this.title = title; }
    public String getUnit() { return unit; }
    public void setUnit(String unit) { this.unit = unit; }
    public String getResident() { return resident; }
    public void setResident(String resident) { this.resident = resident; }
    public String getCategory() { return category; }
    public void setCategory(String category) { this.category = category; }
    public String getSeverity() { return severity; }
    public void setSeverity(String severity) { this.severity = severity; }
    public String getDate() { return date; }
    public void setDate(String date) { this.date = date; }
    public String getStatus() { return status; }
    public void setStatus(String status) { this.status = status; }
    public String getDesc() { return desc; }
    public void setDesc(String desc) { this.desc = desc; }
    public String getAssignedStaff() { return assignedStaff; }
    public void setAssignedStaff(String assignedStaff) { this.assignedStaff = assignedStaff; }
}
