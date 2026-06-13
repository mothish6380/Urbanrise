package com.example.smartappartment.models;

import com.google.gson.annotations.SerializedName;

public class OtpRequest {
    @SerializedName("email")
    private String email;
    @SerializedName("otp")
    private String otp;

    public OtpRequest(String email) {
        this.email = email;
    }

    public OtpRequest(String email, String otp) {
        this.email = email;
        this.otp = otp;
    }

    public String getEmail() { return email; }
    public String getOtp() { return otp; }
}
