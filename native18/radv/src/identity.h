#include "renderer.h"

static int hardware(VkPhysicalDevice pd) {
    VkPhysicalDeviceDriverProperties driver = {.sType=VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_DRIVER_PROPERTIES};
    VkPhysicalDeviceProperties2 prop = {.sType=VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PROPERTIES_2,.pNext=&driver};
    vkGetPhysicalDeviceProperties2(pd,&prop);
    const VkPhysicalDeviceProperties *p=&prop.properties;
    printf("OE_GPU %s device=0x%08x vendor=0x%04x type=%d driver=%s id=%d %s\n",
           p->deviceName,p->deviceID,p->vendorID,p->deviceType,driver.driverName,driver.driverID,driver.driverInfo);
    // radv_xclipse_device_id() returns chip_rev for this chip, not PCI 73a0.
    // Never use the ARIEL name alone to identify an SM-X520.
    if (driver.driverID!=VK_DRIVER_ID_MESA_RADV ||
        p->deviceType==VK_PHYSICAL_DEVICE_TYPE_CPU || !x540_label(p->deviceName)) {
        puts("FAIL expected hardware RADV on Xclipse 540");
        return 0;
    }
    if (strcasestr(p->deviceName,"RADV ARIEL") && p->deviceID!=0x02300100u) {
        puts("FAIL ARIEL revision mismatch, expected 0x02300100");
        return 0;
    }
    return 1;
}
