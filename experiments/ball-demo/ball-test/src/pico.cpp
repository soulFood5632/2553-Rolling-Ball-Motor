
#include <Arduino.h>

void setup() {
    Serial.begin(11520);
    Serial.println("Hello from ESP32-PICO-KIT!");
}

void loop() {
    Serial.printf("Random value: %08X\n", esp_random());
    delay(1000);
}

#include <Arduino.h>
#include <Wire.h>
#include <NimBLEDevice.h>
#include <SparkFun_ICM_20948.h>

#define IMU_ADDRESS 0x68   // Default I2C address for ICM-20948
ICM_20948_I2C imu;

static NimBLECharacteristic *pCharacteristic;
bool deviceConnected = false;

// Create a BLE Service and Characteristic UUID
#define SERVICE_UUID        "12345678-1234-5678-1234-56789abcdef0"
#define CHARACTERISTIC_UUID "abcdef12-3456-789a-bcde-f0123456789a"

// Structure to hold IMU data
typedef struct __attribute__((packed)) {
    uint32_t timestamp_ms;
    float acc[3];
    float gyr[3];
    float mag[3];
    float temp;
} IMUData_t;

IMUData_t imuData;

// Callbacks for BLE connection state
class ConnCallbacks : public NimBLEServerCallbacks {
    void onConnect(NimBLEServer* server) {
        deviceConnected = true;
        Serial.println("Device connected");
    }
    void onDisconnect(NimBLEServer* server) {
        deviceConnected = false;
        Serial.println("Device disconnected");
        server->startAdvertising();  // Restart advertising after disconnect
    }
};

void setupIMU() {
    Wire.begin();
    if (imu.begin(Wire, IMU_ADDRESS) != ICM_20948_Stat_Ok) {
        Serial.println("IMU not detected");
        while (1);
    }

    imu.initializeDMP();  // Optional: Enable Digital Motion Processor
    Serial.println("IMU initialized");
}

void setupBLE() {
    NimBLEDevice::init("ESP32_IMU");
    NimBLEServer *pServer = NimBLEDevice::createServer();
    pServer->setCallbacks(new ConnCallbacks());

    NimBLEService *pService = pServer->createService(SERVICE_UUID);
    pCharacteristic = pService->createCharacteristic(
        CHARACTERISTIC_UUID,
        NIMBLE_PROPERTY::NOTIFY
    );

    pService->start();
    NimBLEAdvertising *pAdvertising = NimBLEDevice::getAdvertising();
    pAdvertising->addServiceUUID(SERVICE_UUID);
    NimBLEDevice::startAdvertising();

    Serial.println("BLE Advertising Started");
}

void setup() {
    Serial.begin(115200);
    setupIMU();
    setupBLE();
}

void loop() {
    if (deviceConnected) {
        imu.getAGMT();  // Read accelerometer, gyro, magnetometer, temperature

        imuData.timestamp_ms = millis();
        imuData.acc[0] = imu.accX();
        imuData.acc[1] = imu.accY();
        imuData.acc[2] = imu.accZ();
        imuData.gyr[0] = imu.gyrX();
        imuData.gyr[1] = imu.gyrY();
        imuData.gyr[2] = imu.gyrZ();
        imuData.mag[0] = imu.magX();
        imuData.mag[1] = imu.magY();
        imuData.mag[2] = imu.magZ();
        imuData.temp = imu.temp();

        // Send binary IMU data over BLE
        pCharacteristic->setValue((uint8_t*)&imuData, sizeof(imuData));
        pCharacteristic->notify();

        // Debug print
        Serial.printf("T=%u ms | Acc: %.2f,%.2f,%.2f | Gyr: %.2f,%.2f,%.2f | Mag: %.2f,%.2f,%.2f | Temp: %.2f\n",
            imuData.timestamp_ms,
            imuData.acc[0], imuData.acc[1], imuData.acc[2],
            imuData.gyr[0], imuData.gyr[1], imuData.gyr[2],
            imuData.mag[0], imuData.mag[1], imuData.mag[2],
            imuData.temp
        );

        delay(100);  // 10Hz rate
    }
}

