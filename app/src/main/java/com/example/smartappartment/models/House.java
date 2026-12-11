package com.example.smartappartment.models;

import com.google.gson.annotations.SerializedName;

public class House {
    @SerializedName("id")
    private String id;

    @SerializedName("block_id")
    private String blockId;

    @SerializedName("floor")
    private String floor;

    @SerializedName("owner")
    private String owner;

    @SerializedName("type")
    private String type;

    @SerializedName("count")
    private int count;

    @SerializedName("agreement")
    private String agreement;

    @SerializedName("rent")
    private String rent;

    @SerializedName("dues")
    private int dues;

    @SerializedName("email")
    private String email;

    @SerializedName("phone")
    private String phone;

    // Getters and Setters
    public String getId() {
        return id;
    }

    public void setId(String id) {
        this.id = id;
    }

    public String getBlockId() {
        return blockId;
    }

    public void setBlockId(String blockId) {
        this.blockId = blockId;
    }

    public String getFloor() {
        return floor;
    }

    public void setFloor(String floor) {
        this.floor = floor;
    }

    public String getOwner() {
        return owner;
    }

    public void setOwner(String owner) {
        this.owner = owner;
    }

    public String getType() {
        return type;
    }

    public void setType(String type) {
        this.type = type;
    }

    public int getCount() {
        return count;
    }

    public void setCount(int count) {
        this.count = count;
    }

    public String getAgreement() {
        return agreement;
    }

    public void setAgreement(String agreement) {
        this.agreement = agreement;
    }

    public String getRent() {
        return rent;
    }

    public void setRent(String rent) {
        this.rent = rent;
    }

    public int getDues() {
        return dues;
    }

    public void setDues(int dues) {
        this.dues = dues;
    }

    public String getEmail() {
        return email;
    }

    public void setEmail(String email) {
        this.email = email;
    }

    public String getPhone() {
        return phone;
    }

    public void setPhone(String phone) {
        this.phone = phone;
    }
}
