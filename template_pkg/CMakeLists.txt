cmake_minimum_required(VERSION 3.20)

## the package name is the name of the directory this cmake file is in
get_filename_component(PACKAGE_NAME ${CMAKE_CURRENT_SOURCE_DIR} NAME)

################################
##  CONFIGURE THIS FILE HERE  ##
################################

set(ROS_DEPENDS
    ament_cmake
    rclcpp
    std_msgs
    ${PACKAGE_NAME}_interfaces
  )

set(EXTERNAL_DEPENDS

  )

# CMake targets or libraries to link from EXTERNAL_DEPENDS (eg Eigen3::Eigen)
set(EXTERNAL_DEPENDS_LIB

  )


message(STATUS "Creating Package: ${PACKAGE_NAME}")
project(${PACKAGE_NAME})


add_compile_definitions(CMAKE_PACKAGE_NAME=${PACKAGE_NAME})

# Default to C++17 for humble
if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 17)
endif()

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

###
###  Add dependencies
###

foreach(DEPEND ${ROS_DEPENDS} ${EXTERNAL_DEPENDS})
  find_package(${DEPEND} REQUIRED)
endforeach(DEPEND)

# collect the CMake targets exported by each ROS dependency
set(ROS_DEPENDS_TARGETS "")
foreach(DEPEND ${ROS_DEPENDS})
  list(APPEND ROS_DEPENDS_TARGETS ${${DEPEND}_TARGETS})
endforeach(DEPEND)


# read the version number from package.xml
ament_package_xml()
string(REGEX MATCH "^[0-9]+" PACKAGE_VERSION_MAJOR ${${PROJECT_NAME}_VERSION})

################
## Find files ##
################

file(GLOB_RECURSE HDRS CONFIGURE_DEPENDS
  "include/${PROJECT_NAME}/*.h"
  "include/${PROJECT_NAME}/*.hpp"
  "src/*.hpp"
)
file(GLOB_RECURSE SRCS CONFIGURE_DEPENDS
  "src/*.cpp"
)
file(GLOB NODES CONFIGURE_DEPENDS
  "nodes/*.cpp"
)

###########
## Build ##
###########

# Everything in src/ is compiled once into a shared library (lib${PROJECT_NAME}.so).
# The nodes link to it, and other packages can use it with:
#   find_package(${PROJECT_NAME} REQUIRED)
#   target_link_libraries(my_target PUBLIC ${PROJECT_NAME}::${PROJECT_NAME})
set(LIBRARY ${PROJECT_NAME}_lib)
if(SRCS)
  add_library(${LIBRARY} SHARED ${HDRS} ${SRCS})
  set_target_properties(${LIBRARY} PROPERTIES
    OUTPUT_NAME ${PROJECT_NAME}
    VERSION ${${PROJECT_NAME}_VERSION}
    SOVERSION ${PACKAGE_VERSION_MAJOR}
  )
  set(LIBRARY_SCOPE PUBLIC)
  set(LIBRARY_EXPORT_OPTIONS HAS_LIBRARY_TARGET)
else()  # nothing to compile, so make it a header-only library
  add_library(${LIBRARY} INTERFACE)
  set(LIBRARY_SCOPE INTERFACE)
  set(LIBRARY_EXPORT_OPTIONS "")
endif()
set_target_properties(${LIBRARY} PROPERTIES EXPORT_NAME ${PROJECT_NAME})
target_link_libraries(${LIBRARY} ${LIBRARY_SCOPE} ${ROS_DEPENDS_TARGETS} ${EXTERNAL_DEPENDS_LIB})
target_include_directories(${LIBRARY} ${LIBRARY_SCOPE}
  "$<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>"
  "$<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include/${PROJECT_NAME}>"
  "$<INSTALL_INTERFACE:include/${PROJECT_NAME}>"
)

set(EXECUTABLES "")  # for installing later

message(STATUS "building ${PROJECT_NAME} node: ")

foreach(NODE_FILE ${NODES})
  get_filename_component(NODE_NAME ${NODE_FILE} NAME_WE)
  message(STATUS "  - " ${NODE_NAME})
  list(APPEND EXECUTABLES ${NODE_NAME})
  add_executable(${NODE_NAME} ${NODE_FILE})
  target_link_libraries(${NODE_NAME} PRIVATE ${LIBRARY})
  # lets an installed node find the library when it is started directly
  set_target_properties(${NODE_NAME} PROPERTIES INSTALL_RPATH "$ORIGIN/..")
endforeach(NODE_FILE)


message(STATUS "  Installing: " ${EXECUTABLES})
install(TARGETS
  ${EXECUTABLES}
  DESTINATION lib/${PROJECT_NAME}/
)
install(TARGETS ${LIBRARY}
  EXPORT export_${PROJECT_NAME}
  ARCHIVE DESTINATION lib
  LIBRARY DESTINATION lib
  RUNTIME DESTINATION bin
)
install(DIRECTORY
  include/
  DESTINATION include/${PROJECT_NAME}
)
install(DIRECTORY
  launch
  DESTINATION share/${PROJECT_NAME}/
)
install(DIRECTORY
  config
  DESTINATION share/${PROJECT_NAME}/
)

############
## Export ##
############

# lets other packages find the library and everything it depends on
set(EXPORT_DEPENDS ${ROS_DEPENDS} ${EXTERNAL_DEPENDS})
list(REMOVE_ITEM EXPORT_DEPENDS ament_cmake)
ament_export_targets(export_${PROJECT_NAME} ${LIBRARY_EXPORT_OPTIONS})
ament_export_dependencies(${EXPORT_DEPENDS})

#############
## testing ##
#############

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  ament_lint_auto_find_test_dependencies()
endif()

ament_package()
