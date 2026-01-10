
// #include <Wire.h>
// #include <Arduino.h>

// void setup() {
//   Serial.begin(115200);
//   Wire.begin();

//   Serial.println("Scanning...");
//   delay(200);
// }

// void loop() {
//   for (uint8_t addr = 1; addr < 127; addr++) {
//     Wire.beginTransmission(addr);
//     if (Wire.endTransmission() == 0) {
//       Serial.print("Found device at 0x");
//       Serial.println(addr, HEX);
//       delay(1);
//     } else {
//         Serial.printf("No device at 0x%02X\n", addr);
//     }
//   }
//   Serial.println("Done.");
//   delay(2000);
// }

// #include <Arduino.h>
// #include <Wire.h>
// #include <NimBLEDevice.h>
// #include <ICM20948_WE.h>

// #define IMU_ADDRESS 0x68   // Default I2C address for ICM-20948
// ICM20948_WE myIMU = ICM20948_WE(IMU_ADDRESS);

// static NimBLECharacteristic *pCharacteristic;
// bool deviceConnected = false;

// // Create a BLE Service and Characteristic UUID
// #define SERVICE_UUID        "12345678-1234-5678-1234-56789abcdef0"
// #define CHARACTERISTIC_UUID "abcdef12-3456-789a-bcde-f0123456789a"

// // Structure to hold IMU data
// typedef struct __attribute__((packed)) {
//     uint32_t timestamp_ms;
//     float acc[3];
//     float gyr[3];
//     float mag[3];
//     float quat[4];
//     float temp;
// } IMUData_t;

// IMUData_t imuData;

// // Callbacks for BLE connection state
// class ConnCallbacks : public NimBLEServerCallbacks {
//     void onConnect(NimBLEServer* server) {
//         deviceConnected = true;
//         Serial.println("Device connected");
//     }
//     void onDisconnect(NimBLEServer* server) {
//         deviceConnected = false;
//         Serial.println("Device disconnected");
//         server->startAdvertising();  // Restart advertising after disconnect
//     }
// };

// void setupIMU() {
//     Wire.begin();

//     if(!myIMU.init()) {
//     Serial.println("ICM20948 does not respond");
//   }
//   else {
//     Serial.println("ICM20948 is connected");
//   }

//       if (!myIMU.initMagnetometer()) {
        
//     Serial.println("Magnetometer does not respond");
//   }
//   else {
//     Serial.println("Magnetometer is connected");
//   }


//   myIMU.setMagOpMode(AK09916_CONT_MODE_100HZ);

//   myIMU.setAccDLPF(ICM20948_DLPF_6); 
//   myIMU.setGyrDLPF(ICM20948_DLPF_6);  
    

  
  

  

//   deviceConnected = true;
//   delay(10);

// }

// void setupBLE() {
//     NimBLEDevice::init("ESP32_IMU");
//     NimBLEServer *pServer = NimBLEDevice::createServer();
//     pServer->setCallbacks(new ConnCallbacks());

//     NimBLEService *pService = pServer->createService(SERVICE_UUID);
//     pCharacteristic = pService->createCharacteristic(
//         CHARACTERISTIC_UUID,
//         NIMBLE_PROPERTY::NOTIFY
//     );

//     pService->start();
//     NimBLEAdvertising *pAdvertising = NimBLEDevice::getAdvertising();
//     pAdvertising->addServiceUUID(SERVICE_UUID);
//     NimBLEDevice::startAdvertising();

//     Serial.println("BLE Advertising Started");
// }

// void setup() {
//     Serial.begin(115200);
//     setupIMU();
//     setupBLE();
//     delay(100);
// }

// void loop() {

//     xyzFloat acceleration;
//     xyzFloat gyroscope;
//     xyzFloat magentometer;

//     if (deviceConnected) {
//         myIMU.readSensor();  // Read accelerometer, gyro, magnetometer, temperature

//         myIMU.getGValues(&acceleration);
//         myIMU.getGyrValues(&gyroscope);
//         myIMU.getMagValues(&magentometer);

//         float tempurature = myIMU.getTemperature();

//         imuData.timestamp_ms = millis();
//         imuData.acc[0] = acceleration.x;
//         imuData.acc[1] = acceleration.y;
//         imuData.acc[2] = acceleration.z;
//         imuData.gyr[0] = gyroscope.x;
//         imuData.gyr[1] = gyroscope.y;
//         imuData.gyr[2] = gyroscope.z;
//         imuData.mag[0] = magentometer.x;
//         imuData.mag[1] = magentometer.y;
//         imuData.mag[2] = magentometer.z;
//         imuData.temp = tempurature;

//         // Send binary IMU data over BLE
//         pCharacteristic->setValue((uint8_t*)&imuData, sizeof(imuData));
//         pCharacteristic->notify();

//         // Debug print
//         Serial.printf("T=%u ms | Acc: %.2f,%.2f,%.2f | Gyr: %.2f,%.2f,%.2f | Mag: %.2f,%.2f,%.2f | Temp: %.10f\n",
//             imuData.timestamp_ms,
//             imuData.acc[0], imuData.acc[1], imuData.acc[2],
//             imuData.gyr[0], imuData.gyr[1], imuData.gyr[2],
//             imuData.mag[0], imuData.mag[1], imuData.mag[2],
//             imuData.temp
//         );

//         delay(10);  // 10Hz rate
//     }
// }

#include <Arduino.h>
#include <Wire.h>
#include <NimBLEDevice.h>
#include "SparkFun_BNO08x_Arduino_Library.h"

BNO08x fsm30x;

// BLE setup
static NimBLECharacteristic *pCharacteristic;
bool deviceConnected = false;

#define SERVICE_UUID        "12345678-1234-5678-1234-56789abcdef0"
#define CHARACTERISTIC_UUID "abcdef12-3456-789a-bcde-f0123456789a"

// BLE IMU data structure (unchanged)
typedef struct __attribute__((packed)) {
    uint32_t timestamp_ms;
    float acc[3];
    float gyr[3];
    float mag[3];
    float temp;   // FSM30X does NOT output temperature
    float quat[3];
} IMUData_t;

IMUData_t imuData;

// BLE connection callbacks
class ConnCallbacks : public NimBLEServerCallbacks {
    void onConnect(NimBLEServer* server) {
        deviceConnected = true;
        Serial.println("Device connected");
    }
    void onDisconnect(NimBLEServer* server) {
        deviceConnected = false;
        Serial.println("Device disconnected");
        server->startAdvertising();
    }
};

// Initialize FSM30X IMU
void setupIMU() {
    Wire.begin();  // SDA=21, SCL=22 on ESP32

    if (!fsm30x.begin()) {
        Serial.println("FSM30X (BNO08X) not detected!");
        while (1);
    }
    Serial.println("FSM30X detected!");

    // Enable specific sensor reports (50–100 Hz is safe)
    fsm30x.enableAccelerometer(100);
    fsm30x.enableGyro(100);
    fsm30x.enableMagnetometer(100);

    Serial.println("Sensor reports enabled.");
}

// BLE init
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
    NimBLEDevice::getAdvertising()->addServiceUUID(SERVICE_UUID);
    NimBLEDevice::startAdvertising();

    Serial.println("BLE Advertising Started");
}

void setup() {
    Serial.begin(115200);
    setupIMU();
    setupBLE();
}

// MAIN LOOP
void loop() {
    if (!deviceConnected) return;

    imuData.timestamp_ms = millis();

    // Accelerometer
    imuData.acc[0] = fsm30x.getAccelX();  // m/s^2
    imuData.acc[1] = fsm30x.getAccelY();
    imuData.acc[2] = fsm30x.getAccelZ();

    // Gyroscope
    imuData.gyr[0] = fsm30x.getGyroX();   // rad/s
    imuData.gyr[1] = fsm30x.getGyroY();
    imuData.gyr[2] = fsm30x.getGyroZ();

    // Magnetometer
    imuData.mag[0] = fsm30x.getMagX();    // uT
    imuData.mag[1] = fsm30x.getMagY();
    imuData.mag[2] = fsm30x.getMagZ();

    imuData.quat[0] = fsm30x.getQuatReal();
    imuData.quat[1] = fsm30x.getQuatI();
    imuData.quat[2] = fsm30x.getQuatJ();
    imuData.quat[3] = fsm30x.getQuatK();

    // FSM30X does not expose temperature
    imuData.temp = 0.0f;

    // Send BLE packet
    pCharacteristic->setValue((uint8_t*)&imuData, sizeof(imuData));
    pCharacteristic->notify();

    // Debug output
    Serial.printf("T=%u | ACC(%.3f %.3f %.3f) | GYR(%.3f %.3f %.3f) | MAG(%.3f %.3f %.3f) | QUAT(%.3f %.3f %.3f %.3f)\n",
        imuData.timestamp_ms,
        imuData.acc[0], imuData.acc[1], imuData.acc[2],
        imuData.gyr[0], imuData.gyr[1], imuData.gyr[2],
        imuData.mag[0], imuData.mag[1], imuData.mag[2],
        imuData.quat[0], imuData.quat[1], imuData.quat[2], imuData.quat[3]
    );

    delay(10);  // ~100 Hz
}


// /*
//   Using the BNO08x IMU

//   This example shows how to output the i/j/k/real parts of the rotation vector.
//   https://en.wikipedia.org/wiki/Quaternions_and_spatial_rotation

//   By: Nathan Seidle
//   SparkFun Electronics
//   Date: December 21st, 2017
//   SparkFun code, firmware, and software is released under the MIT License.
// 	Please see LICENSE.md for further details.

//   Originally written by Nathan Seidle @ SparkFun Electronics, December 28th, 2017

//   Adjusted by Pete Lewis @ SparkFun Electronics, June 2023 to incorporate the
//   CEVA Sensor Hub Driver, found here:
//   https://github.com/ceva-dsp/sh2

//   Also, utilizing code from the Adafruit BNO08x Arduino Library by Bryan Siepert
//   for Adafruit Industries. Found here:
//   https://github.com/adafruit/Adafruit_BNO08x

//   Also, utilizing I2C and SPI read/write functions and code from the Adafruit
//   BusIO library found here:
//   https://github.com/adafruit/Adafruit_BusIO

//   Hardware Connections:
//   IoT RedBoard --> BNO08x
//   QWIIC --> QWIIC
//   A4  --> INT
//   A5  --> RST

//   BNO08x "mode" jumpers set for I2C (default):
//   PSO: OPEN
//   PS1: OPEN

//   Serial.print it out at 115200 baud to serial monitor.

//   Feel like supporting our work? Buy a board from SparkFun!
//   https://www.sparkfun.com/products/22857
// */

// #include <Wire.h>

// #include "SparkFun_BNO08x_Arduino_Library.h"  // CTRL+Click here to get the library: http://librarymanager/All#SparkFun_BNO08x
// BNO08x myIMU;

// // For the most reliable interaction with the SHTP bus, we need
// // to use hardware reset control, and to monitor the H_INT pin.
// // The H_INT pin will go low when its okay to talk on the SHTP bus.
// // Note, these can be other GPIO if you like.
// // Define as -1 to disable these features.
// #define BNO08X_INT  A4
// //#define BNO08X_INT  -1
// #define BNO08X_RST  A5
// //#define BNO08X_RST  -1

// #define BNO08X_ADDR 0x4B  // SparkFun BNO08x Breakout (Qwiic) defaults to 0x4B
// //#define BNO08X_ADDR 0x4A // Alternate address if ADR jumper is closed

// // Here is where you define the sensor outputs you want to receive
// void setReports(void) {
//   Serial.println("Setting desired reports");
//   if (myIMU.enableRotationVector() == true) {
//     Serial.println(F("Rotation vector enabled"));
//     Serial.println(F("Output in form i, j, k, real, accuracy"));
//   } else {
//     Serial.println("Could not enable rotation vector");
//   }
// }

// void setup() {
//   Serial.begin(115200);
  
//   while(!Serial) delay(10); // Wait for Serial to become available.
//   // Necessary for boards with native USB (like the SAMD51 Thing+).
//   // For a final version of a project that does not need serial debug (or a USB cable plugged in),
//   // Comment out this while loop, or it will prevent the remaining code from running.
  
//   Serial.println();
//   Serial.println("BNO08x Read Example");

//   Wire.begin();

//   //if (myIMU.begin() == false) {  // Setup without INT/RST control (Not Recommended)
//   if (myIMU.begin(BNO08X_ADDR, Wire, BNO08X_INT, BNO08X_RST) == false) {
//     Serial.println("BNO08x not detected at default I2C address. Check your jumpers and the hookup guide. Freezing...");
//     while (1)
//       ;
//   }
//   Serial.println("BNO08x found!");

//   // Wire.setClock(400000); //Increase I2C data rate to 400kHz

//   setReports();

//   Serial.println("Reading events");
//   delay(100);
// }



// void loop() {
//   delay(10);

//   if (myIMU.wasReset()) {
//     Serial.print("sensor was reset ");
//     setReports();
//   }

//   // Has a new event come in on the Sensor Hub Bus?
//   if (myIMU.getSensorEvent() == true) {

//     // is it the correct sensor data we want?
//     if (myIMU.getSensorEventID() == SENSOR_REPORTID_ROTATION_VECTOR) {

//       float quatI = myIMU.getQuatI();
//       float quatJ = myIMU.getQuatJ();
//       float quatK = myIMU.getQuatK();
//       float quatReal = myIMU.getQuatReal();
//       float quatRadianAccuracy = myIMU.getQuatRadianAccuracy();

//       Serial.print(quatI, 2);
//       Serial.print(F(","));
//       Serial.print(quatJ, 2);
//       Serial.print(F(","));
//       Serial.print(quatK, 2);
//       Serial.print(F(","));
//       Serial.print(quatReal, 2);
//       Serial.print(F(","));
//       Serial.print(quatRadianAccuracy, 2);

//       Serial.println();
//     }
//   }
// }


