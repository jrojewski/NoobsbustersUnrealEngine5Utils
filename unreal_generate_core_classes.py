# import os
# import shutil
# #import subprocess # UAT

# ###############################################################################################
# #--- README ---################################################################################
# ###############################################################################################

# # Put script file in Your Project Directory\Source\ProjectName
# # Provide data for variable in EXECUTION section before starting script

# ###############################################################################################
# #--- DEFINITIONS ---###########################################################################
# ###############################################################################################
# # Create and Return Core path
# def create_core_dir():
#     dirname = 'Core'

#     if os.path.exists(dirname):
#         print("Directory Core exists")
#     else:
#         print("Directory Core does not exist - Core dir wil be created")
#         os.mkdir(dirname)

#     corePath = (os.getcwd() + "\\" + dirname + "\\")

#     #print('CorePath is:') #debug
#     #print(corePath) #debug

#     return corePath
# #############################

# # Create dir for new class files
# def create_class_dir(class_name):
#     path = create_core_dir() + class_name + 's\\'

#     if os.path.exists(class_name + 's'):
#         print("Directory " + class_name + "s" + " exist")
#     else:
#         print("Directory does not exist - " + class_name + "s" + " dir wil be created")
#         os.mkdir(path)

#     #print(path) #debug

#     return path
# ################################

# #--- Classes that inherit from AActor - GameMode, GameState, PlayerState, PlayerController ---#

# # Create headers of classes that inherit from AActor files function
# def create_A_header_file(class_name, prefix, path):
#     file_name = prefix + class_name + '.h'
#     file_content = f'''
# #pragma once

# #include "CoreMinimal.h"
# #include "GameFramework/{class_name}.h"
# #include "{prefix}{class_name}.generated.h"

# UCLASS()
# class {prefix.upper()}_API A{prefix}{class_name} : public A{class_name}
# {{
#     GENERATED_BODY()

# }};
# '''

#     with open(os.path.join(path, file_name), 'w') as file:
#         file.write(file_content)
# ###################################################################

# # Create cpp files of classes that inherit from AActor function
# def create_A_cpp_file(class_name, prefix, path):
#     file_name = prefix + class_name + '.cpp'
#     file_content = f'''

# #include "{prefix}/Core/{class_name}s/{prefix}{class_name}.h"

# '''

#     with open(os.path.join(path, file_name), 'w') as file:
#         file.write(file_content)
# ###############################################################################################

# #--- Classes that inherit from UObject - GameInstance CheatManager ---#########################

# # Create headers files of classes that inherit from UObject files function
# def create_U_header_file(class_name, prefix, path):
#     file_name = prefix + class_name + '.h'

#     if class_name == 'GameInstance':
#         dir_name = 'Engine'
#     else:
#         dir_name = 'GameFramework'

#     file_content = f'''
# #pragma once

# #include "CoreMinimal.h"
# #include "{dir_name}/{class_name}.h"
# #include "{prefix}{class_name}.generated.h"

# UCLASS()
# class {prefix.upper()}_API U{prefix}{class_name} : public U{class_name}
# {{
#     GENERATED_BODY()

# }};
# '''

#     with open(os.path.join(path, file_name), 'w') as file:
#         file.write(file_content)
# ##########################################################################

# # Create cpp files of classes that inherit from UObject files function
# def create_U_cpp_file(class_name, prefix, path):
#     file_name = prefix + class_name + '.cpp'
#     file_content = f'''

# #include "{prefix}/Core/{class_name}s/{prefix}{class_name}.h"

# '''

#     with open(os.path.join(path, file_name), 'w') as file:
#         file.write(file_content)
# ###############################################################################################

# # Create All Classes Function
# def generate_classes(A_class_names, U_class_names, prefix):
#     print('---Class Generation START---')
#     for class_name in A_class_names:
#         print('---Generate: ' + class_name + '---')
#         currentPath = create_class_dir(class_name)
#         create_A_header_file(class_name, prefix, currentPath)
#         create_A_cpp_file(class_name, prefix, currentPath)

#     for class_name in U_class_names:
#         print('---Generate: ' + class_name + '---')
#         currentPath = create_class_dir(class_name)
#         create_U_header_file(class_name, prefix, currentPath)
#         create_U_cpp_file(class_name, prefix, currentPath)

#     print('---Class Generation END---')
# #############################

# # Create Project Main Static Functions Library
# def create_main_funcs_library():
#     print('temp')
# ##############################################

# # Remove temporary directories
# def remove_temp_dirs(project_path):
#     print('---Remove Temp Directories START---')

#     #Binaries
#     if os.path.exists(project_path + "\\Binaries"):
#         shutil.rmtree(project_path + "\\Binaries")
#         print("Binaries Directory REMOVED")
#     else:
#         print("Binaries Directory does not exist")
#     #Intermediate
#     if os.path.exists(project_path + "\\Intermediate"):
#         shutil.rmtree(project_path + "\\Intermediate")
#         print("Intermediate Directory REMOVED")
#     else:
#         print("Intermediate Directory does not exist")
#     #Saved
#     if os.path.exists(project_path + "\\Saved"):
#         shutil.rmtree(project_path + "\\Saved")
#         print("Saved Directory REMOVED")
#     else:
#         print("Saved Directory does not exist")

#     print('---Remove Temp Directories END---')

# ###############################################################################################

# ###############################################################################################
# #--- EXECUTION ---#############################################################################
# ###############################################################################################
# # Provide path to Project
# project_path = 'D:\\Projects\\Ability\\Ability'

# # Provide the class names you want to generate
# A_class_names = ['GameMode', 'GameState', 'PlayerState', 'PlayerController', 'HUD']
# U_class_names = ['GameInstance', 'CheatManager']

# # Provide the prefix name of Project as a parameter
# prefix = 'Ability'

# # Main flow
# print('---NBSTD STUDIO Script for creating Core Classes---')
# print('---SCRIPT START---')
# generate_classes(A_class_names, U_class_names, prefix)
# remove_temp_dirs(project_path)
# print('----SCRIPT END----')

# ###############################################################################################
# #--- WORK IN PROGRESS ---######################################################################
# ###############################################################################################
# # Regenerate Project Function
# #def regenerate_project_files(engine_path, project_path):
# #    uat_path = os.path.join(engine_path, "Engine", "Build", "BatchFiles", "RunUAT.bat")
# #    print("-----uat_path-----")
# #    print(uat_path)
# #    command = [uat_path, "-List", "-project={}".format(project_path)]
# #    print("-----uat_command-----")
# #    print(command)
# #    print("---------------------")

# #    try:
# #        subprocess.check_output(command, shell=True)
# #        print("Project files regenerated successfully.")
# #    except subprocess.CalledProcessError as e:
# #        print("Error regenerating project files:", e.output)

# # Example usage
# #engine_path = "D:\\UnrealEngine\\UE_5.2"
# #project_path = "D:\\Projects\\Smash.uproject"

# #regenerate_project_files(engine_path, project_path)
# ###############################################################################################
