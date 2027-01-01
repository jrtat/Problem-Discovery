@echo off
if not defined BENCH_NODE_EXE set "BENCH_NODE_EXE=node"
"%BENCH_NODE_EXE%" "C:\JRTAT\Application\DSH\deepseek-harness\apps\cli\lib\bin.js" %*
