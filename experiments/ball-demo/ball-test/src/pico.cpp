
// #include <Arduino.h>

// void setup() {
//     Serial.begin(115200);
//     Serial.println("Hello from ESP32-PICO-KIT!");
// }

// void loop() {
//     Serial.printf("Random value: %08X\n", esp_random());
//     delay(1000);
// }

#include <Arduino.h>
#include <Wire.h>
#include <NimBLEDevice.h>
#include <ICM20948_WE.h>

#define IMU_ADDRESS 0x68   // Default I2C address for ICM-20948
ICM20948_WE myIMU = ICM20948_WE(IMU_ADDRESS);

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

    if(!myIMU.init()) {
    Serial.println("ICM20948 does not respond");
  }
  else {
    Serial.println("ICM20948 is connected");
  }

      if (!myIMU.initMagnetometer()) {
        
    Serial.println("Magnetometer does not respond");
  }
  else {
    Serial.println("Magnetometer is connected");
  }


  myIMU.setMagOpMode(AK09916_CONT_MODE_100HZ);

  myIMU.setAccDLPF(ICM20948_DLPF_6); 
  myIMU.setGyrDLPF(ICM20948_DLPF_6);  
    

  
  

  

  deviceConnected = true;
  delay(10);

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
    delay(100);
}

void loop() {

    xyzFloat acceleration;
    xyzFloat gyroscope;
    xyzFloat magentometer;

    if (deviceConnected) {
        myIMU.readSensor();  // Read accelerometer, gyro, magnetometer, temperature

        myIMU.getGValues(&acceleration);
        myIMU.getGyrValues(&gyroscope);
        myIMU.getMagValues(&magentometer);

        float tempurature = myIMU.getTemperature();

        imuData.timestamp_ms = millis();
        imuData.acc[0] = acceleration.x;
        imuData.acc[1] = acceleration.y;
        imuData.acc[2] = acceleration.z;
        imuData.gyr[0] = gyroscope.x;
        imuData.gyr[1] = gyroscope.y;
        imuData.gyr[2] = gyroscope.z;
        imuData.mag[0] = magentometer.x;
        imuData.mag[1] = magentometer.y;
        imuData.mag[2] = magentometer.z;
        imuData.temp = tempurature;

        // Send binary IMU data over BLE
        pCharacteristic->setValue((uint8_t*)&imuData, sizeof(imuData));
        pCharacteristic->notify();

        // Debug print
        Serial.printf("T=%u ms | Acc: %.2f,%.2f,%.2f | Gyr: %.2f,%.2f,%.2f | Mag: %.2f,%.2f,%.2f | Temp: %.10f\n",
            imuData.timestamp_ms,
            imuData.acc[0], imuData.acc[1], imuData.acc[2],
            imuData.gyr[0], imuData.gyr[1], imuData.gyr[2],
            imuData.mag[0], imuData.mag[1], imuData.mag[2],
            imuData.temp
        );

        delay(10);  // 10Hz rate
    }
}

