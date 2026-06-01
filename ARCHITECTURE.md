# 项目架构

## 概述

本项目旨在分析 ETF（交易所交易基金）数据，执行优化策略，并可能进行回测。它包含数据爬取、存储、分析、配置、调度和监控等模块。

## 架构图

```mermaid
graph LR
    A[数据源/外部API] --> B(爬虫模块);
    B --> C{数据存储};
    C --> D(分析模块);
    E(配置模块) --> B;
    E --> D;
    F(主程序/调度器) --> B;
    F --> D;
    D --> G(结果/可视化);
    H(监控/日志) --> B;
    H --> D;
    H --> F;
    I(测试模块) --> D;
    I --> C;
    D --> J(回测);
    C --> J;

    subgraph 数据处理
        B[etf_crawler.py, download_tmf.py]
        C[data/*.csv, data/storage/storage.py]
    end

    subgraph 分析与执行
        D[etf_analyzer*.py, analyze_etfs.py]
        F[main.py, run_analysis.py, scheduler.py]
        J[test_backtest.py]
    end

    subgraph 支持模块
        E[etf_config.py]
        H[logger.py, monitor.py]
        I[test_*.py]
        G[optimization_results.png]
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
```

## 组件说明

*   **数据源/外部API (A):** 提供原始 ETF 数据的外部来源。
*   **爬虫模块 (B):** (`etf_crawler.py`, `download_tmf.py`, `data/crawler/crawler.py`) 负责从数据源获取 ETF 数据。
*   **数据存储 (C):** (`data/` 目录下的 CSV 文件, `data/storage/storage.py`) 存储爬取的原始数据和处理后的数据。
*   **分析模块 (D):** (`etf_analyzer.py`, `etf_analyzer_v2.py`, `analyze_etfs.py`) 核心分析逻辑，执行 ETF 策略分析和优化计算。
*   **配置模块 (E):** (`etf_config.py`) 提供项目运行所需的配置参数，如 API 密钥、分析参数等。
*   **主程序/调度器 (F):** (`main.py`, `run_analysis.py`, `scheduler.py`) 程序的入口点，协调各个模块的执行流程，可能包含定时任务调度。
*   **结果/可视化 (G):** (`optimization_results.png`) 存储或展示分析结果，例如优化图表。
*   **监控/日志 (H):** (`logger.py`, `monitor.py`) 记录程序运行日志，监控系统状态。
*   **测试模块 (I):** (`test_*.py`) 包含单元测试和集成测试，确保各模块功能的正确性。
*   **回测 (J):** (`test_backtest.py`, `data/*_backtest.csv`) 使用历史数据测试分析策略的效果。

## 数据流

1.  **数据获取:** `爬虫模块` 根据 `配置模块` 的设置，从 `数据源` 获取数据。
2.  **数据存储:** 获取到的数据存储在 `数据存储` 模块中（主要是 CSV 文件）。
3.  **数据分析:** `主程序/调度器` 触发 `分析模块`，`分析模块` 从 `数据存储` 读取数据，并结合 `配置模块` 的参数进行分析。
4.  **结果输出:** 分析结果可能输出到 `结果/可视化` 或更新 `数据存储`。
5.  **回测:** `回测` 模块利用 `数据存储` 中的历史数据和回测数据，对 `分析模块` 中的策略进行有效性验证。
6.  **监控与日志:** `监控/日志` 模块在整个流程中记录关键信息和错误。
7.  **测试:** `测试模块` 独立运行，验证 `分析模块` 和 `数据存储` 等核心组件的逻辑。
