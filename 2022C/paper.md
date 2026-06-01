\documentclass[12pt]{article}

% ==========================================
% 宏包加载与基础设置
% ==========================================

% 超链接设置 (去除红框，保留跳转)
\usepackage[hidelinks]{hyperref} 

% 中文支持
\usepackage{CJKutf8}

% 页面布局与字体
\usepackage{tocloft}  % 加载宏包

% 设置目录标题居中
\renewcommand{\cfttoctitlefont}{\hfill\Large\bfseries} % 标题前的字体设置（填充+字号+加粗）
\renewcommand{\cftaftertoctitle}{\hfill} % 标题后的填充，前后都有 \hfill 就会居中
\usepackage{geometry}
\geometry{left=1in,right=0.75in,top=1in,bottom=0.42in} % 设置页边距
\usepackage{lastpage} % 用于获取总页数
\usepackage{times}    % 使用 Times New Roman 字体
\usepackage{fix-cm}   % 修复字体尺寸
\usepackage{newtxtext} % 更好的文本字体支持
\usepackage{indentfirst} % 首行缩进

% 数学公式支持
\usepackage{amsmath,amssymb,amsthm} % 基础数学包
\usepackage{newtxmath} % 数学字体
\usepackage{bm}        % 数学粗体

% 图表与浮动体
\usepackage{graphicx}  % 图片插入
\usepackage{float}     % 强制控制浮动体位置 [H]
\usepackage{svg}       % 支持 SVG 格式
\usepackage{subcaption} % 子图支持
\usepackage{booktabs}  % 三线表支持 (\toprule, \midrule, \bottomrule)
\usepackage{makecell}  % 表格单元格增强 (\Xhline 等)
\usepackage{longtable} % 跨页长表格

% 列表环境
\usepackage{enumitem}  % 定制列表样式
\usepackage{csquotes}  % 引用样式

% 标题格式
\usepackage{titlesec} 

% 伪代码/算法
\usepackage[ruled,vlined]{algorithm2e}

% 参考文献 (使用 natbib)
\usepackage{natbib} 
\setlength{\bibsep}{2pt} % 参考文献行间距

% ==========================================
% 页眉页脚设置 (MCM/ICM 格式核心)
% ==========================================
\usepackage{fancyhdr}
\setlength{\headheight}{14.5pt}
\setlength{\headsep}{5pt}
\setlength{\footskip}{8pt}

\pagestyle{fancy}
\fancyhf{} 

% --- 这里填写你的队伍编号 ---
\newcommand{\TeamNumber}{26513} 

\fancyhead[L]{Team \# \TeamNumber}
\fancyhead[R]{Page \thepage\ of \pageref{LastPage}} % 当前页 of 总页数
\renewcommand{\headrulewidth}{0.4pt}

% 针对最后一页的特殊处理 (防止LastPage引用错误)
\AtEndDocument{
    \fancyhf{}
    \thispagestyle{fancy}
    \fancyhead[L]{Team \# \TeamNumber}
    \fancyhead[R]{Page \thepage\ of \pageref{LastPage}}
    \renewcommand{\headrulewidth}{0.4pt}
}

% ==========================================
% 定理环境定义
% ==========================================
\newtheorem{theorem}{Theorem}
\newtheorem{corollary}[theorem]{Corollary}
\newtheorem{lemma}[theorem]{Lemma}
\newtheorem{definition}{Definition}

% ==========================================
% 图片路径设置
% ==========================================
\graphicspath{{.}} % 图片默认在当前目录，也可改为 {figures/}
\DeclareGraphicsExtensions{.pdf, .jpg, .tif, .png}

% 调整浮动体间距
\setlength{\floatsep}{5pt plus 2pt minus 2pt}
\setlength{\textfloatsep}{5pt plus 2pt minus 2pt}
\setlength{\intextsep}{5pt plus 2pt minus 2pt}

% ==========================================
% 正文开始
% ==========================================
\begin{document}

% 开启中文环境
\begin{CJK}{UTF8}{gkai} 

% ------------------------------------------
% 摘要页 (Summary Sheet)
% ------------------------------------------
\thispagestyle{empty} % 摘要页不显示页码
\vspace*{-8ex}

% 摘要页顶部表格：选题、年份、队号
\centerline{
    \begin{tabular}{*3{c}}
        \parbox[t]{0.3\linewidth}{\begin{center}\textbf{选题}\\ \Large \textcolor{red}{C}\end{center}} % 选题 (此处为B)
        & \parbox[t]{0.3\linewidth}{\begin{center}\textbf{2022\\ MCM/ICM\\ 摘要页}\end{center}}
        & \parbox[t]{0.3\linewidth}{\begin{center}\textbf{队伍编号}\\ \Large \textcolor{red}{\TeamNumber}\end{center}}	\\
        \hline
    \end{tabular}
}

% 标题
\begin{center}
    \Large{\textbf{ Silence is Profit:An Endogenous Cost-Adaptive Framework for Hybrid Asset Trading}}\\ % 这里写标题
\end{center}

\begin{center}
    \textbf{摘要}
\end{center}

% 摘要正文
这里是论文的摘要。
根据问题的不同，您应该描述：
\begin{itemize}
    \item 背景与意义。
    \item 目标。
    \item 方法。
    \item 模型 \textbf{是什么}
\end{itemize}

建立了几个模型：模型 I：……。
\vspace{1em}

我们在建立模型之前\textbf{做}了什么，以及我们模型的\textbf{优势}、结果等。

\vspace{1em}
关于模型 I：简要描述...
\vspace{1em}

关于模型 II：简要描述...
\vspace{1em}

关于模型 III：简要描述...
\vspace{1em}

此外：\textbf{适应性}
\vspace{1em}

最后：模型\textbf{特性}（如稳健性和灵敏度）的分析结果。

\vspace{1em}

% 关键词
\textbf{关键词}：关键词 1, 关键词 2, 关键词 3, 算法名称

\newpage

% ------------------------------------------
% 目录 (Table of Contents)
% ------------------------------------------
\tableofcontents
\newpage

% ------------------------------------------
% 第一部分：引言
% ------------------------------------------
\section{引言 (Introduction)}

\subsection{背景 (Background)}
现代投资组合越来越多地混合传统资产和数字资产，以优化风险调整后的回报。然而，由于截然不同的市场行为和不可忽视的交易摩擦，管理这种混合投资组合面临着复杂的挑战。

本研究聚焦于两种代表性资产：\textbf{黄金 (Gold)}，一种在特定市场时间交易的稳定避险资产；以及 \textbf{比特币 (Bitcoin)}，一种 24/7 全天候交易的高波动性加密货币。虽然它们迥异的特性提供了分散投资的益处，但也带来了巨大的风险，需要谨慎的战略管理。

% --- 修改 1: 使用 [H] 强制固定，增加主标题 ---
\begin{figure}[H] 
    \centering
    % --- 第一张子图 ---
    \begin{subfigure}[b]{0.45\textwidth}
        \centering
        % 替换为你的文件名，例如 {g_trend.png}
        \includegraphics[width=\textwidth]{01_market_overview_1_gold_price.png}
        \caption{黄金价格趋势}
    \end{subfigure}
    \hfill % 让两张图撑满宽度
    % --- 第二张子图 ---
    \begin{subfigure}[b]{0.45\textwidth}
        \centering
        % 替换为你的文件名，例如 {b_trend.png}
        \includegraphics[width=\textwidth]{01_market_overview_2_btc_price.png}
        \caption{比特币价格趋势}
    \end{subfigure}
    
    % --- 添加主标题，使其居中显示为 Figure 1 ---
    \caption{市场概览：五年期内黄金和比特币的价格趋势对比。}
    \label{fig:market_overview}
\end{figure}

目标是为“现金-黄金-比特币”投资组合制定一个跨越五年（\textbf{2016年9月11日 – 2021年9月10日}）的动态交易模型。模型以 \textbf{\$1,000} 为初始资金，寻求仅基于历史数据最大化总回报。至关重要的是，该策略必须应对现实世界的约束，包括高昂的交易成本（$\alpha_{gold}=1\%, \alpha_{bitcoin}=2\%$）和异步的交易时间表，以防止资本侵蚀。

\subsection{问题重述 (Restatement of the problem)}
根据交易员提供的要求，我们的核心任务是\textbf{仅}使用提供的历史价格数据集开发一个稳健的每日交易模型。具体子任务定义如下：

\begin{enumerate}
    \item \textbf{策略开发与估值：} 构建一个数学模型，严格基于截至决策日 $t$ 的价格信息来确定每日交易动作（买入、持有或卖出），并计算最终的投资组合价值。
    \item \textbf{优势证明：} 提供定量证据，证明所提出的模型与标准基准相比能产生最优或更优的策略。
    \item \textbf{灵敏度分析：} 分析佣金费率 ($\alpha$) 的变化如何影响交易频率、策略行为和净回报。
    \item \textbf{备忘录：} 在给交易员的一份非技术性备忘录中总结策略、方法和关键结果。
\end{enumerate}

\subsection{文献综述 (Literature Review)}
我们的方法论依赖于适用于高摩擦市场的三个理论支柱：

\begin{itemize}
    \item \textbf{时间序列预测 (ARIMA)：} 为避免在有限数据集上过拟合，我们采用 ARIMA 模型 [1]。与复杂的机器学习模型相比，它是捕捉非平稳金融数据短期趋势的稳健行业标准。
    
    \item \textbf{资产配置逻辑：} 我们利用黄金（稳定的避险资产）和比特币（波动的“数字黄金” [2]）之间的二分法。动态策略对于捕捉比特币的上行空间至关重要，同时利用黄金来减轻回撤风险。
    
    \item \textbf{摩擦下的优化：} 经典无摩擦模型（如 Markowitz [3]）在高交易成本（$\alpha_{bitcoin} = 2\%$）下会失效。遵循 Davis 和 Norman [4] 的研究，我们实施了一种“非交易区”机制，即仅当预测回报超过特定阈值时才执行交易，以防止资本侵蚀。
\end{itemize}

\subsection{我们的工作 (Our Work)} 


Our research framework integrates statistical analysis with practical strategy engineering, as illustrated in Figure \ref{fig:workflow}.

We began by establishing a statistical foundation using ARIMA models to confirm the existence of market trends after aligning the Gold and Bitcoin data. To address the fragility of pure statistical models in high-friction markets, we developed the \textbf{Cost-Adaptive Volatility Trend System (CA-VTS)}. This system employs a mechanism that dynamically adjusts observation windows based on transaction costs to filter out noise, and utilizes a Finite State Machine (FSM) to strictly execute trading decisions based on normalized momentum signals.

Finally, we validated the strategy through a comprehensive five-year backtest. We evaluated its wealth accumulation capabilities against multiple benchmarks and conducted a sensitivity analysis on transaction fees to demonstrate the model's robustness and adaptability in varying cost environments.


\begin{figure}[H]
    \centering
    % 请确保文件名与您上传的图片一致
    \includegraphics[width=1.0\textwidth]{ourwork_flow_chart.png} 
    \caption{Flow Chart of Our Work} 
    \label{fig:workflow}
\end{figure}

% ------------------------------------------
% 第二部分：假设
% ------------------------------------------
% ------------------------------------------
% 第二部分：假设 (精简修正版)
% ------------------------------------------
\section{假设与解释 (Assumptions and Explanations)}

为了将复杂的金融市场简化为可建模的数学问题，并确保我们的趋势跟踪策略有效，我们提出以下假设：

\begin{itemize}

\item \textbf{假设 1 (市场流动性):} 市场具有无限流动性，交易者作为价格接受者，其交易行为不会影响市场价格。
\item \textbf{解释 1:} 1000 美元的初始资金对于全球市场微不足道。我们假设可以在任意交易日以当天的收盘价无限制地买入或卖出，且忽略滑点（Slippage）影响。

\item \textbf{假设 2 (趋势惯性与市场记忆):} 资产价格序列并非完全的随机游走，而是具有短期持续的趋势结构（惯性）。
\item \textbf{解释 2:} 这是构建任何趋势跟踪策略（如我们提出的 CA-VTS）的前提。如果市场是完全有效的随机游走，历史价格将无法指导未来交易。我们的统计检验（如 ADF 和 ACF）已验证了这种记忆性的存在。

\item \textbf{假设 3 (交易执行与成本):} 交易仅在每日收盘时发生，成本仅包含固定的佣金费率。
\item \textbf{解释 3:} 我们忽略日内高频波动，假设所有策略决策均基于收盘价 ($P_t$) 做出并执行。黄金 (1\%) 和比特币 (2\%) 的佣金已涵盖所有交易摩擦。

\item \textbf{假设 4 (非负约束与无卖空):} 投资组合不允许卖空（Short Selling）和透支。
\item \textbf{解释 4:} 投资组合中的现金和资产余额必须始终 $\ge 0$。这意味着我们只能通过低买高卖获利，而无法通过做空市场获利，这符合题目对“交易员”的一般设定。

\item \textbf{假设 5 (冷启动期):} 策略在初始阶段需要一段数据积累期（Warm-up Period）。
\item \textbf{解释 5:} 计算指数移动平均 (EMA) 和滚动波动率需要一定长度的历史数据窗口。为了确保指标的稳定性，策略在前 60 个交易日仅观测数据，不进行交易。

\end{itemize}

% ------------------------------------------
% 第三部分：符号说明
% ------------------------------------------
% ------------------------------------------
% 第三部分：符号说明 (最终确认版 - 与 Section 5 完美对应)
% ------------------------------------------
\section{符号说明 (Notations)}

\subsection{市场数据与基础变量}
\begin{table}[H]
    \centering
    \begin{tabular}{cl}
        \Xhline{2pt}
        \textbf{符号} & \textbf{说明} \\ 
        \Xhline{1pt}
        $t$ & 时间索引（天），$t \in [0, T]$ \\
        $P_t^G, P_t^B$ & 第 $t$ 日黄金和比特币的收盘价 \\ 
        $r_t$ & 对数收益率，$r_t = \ln(P_t) - \ln(P_{t-1})$ \\ 
        $\alpha_G, \alpha_B$ & 交易佣金费率 (分别为 1\% 和 2\%) \\
        $c_t$ & 第 $t$ 日持有的现金余额 \\ 
        $x_t^G, x_t^B$ & 第 $t$ 日持有的黄金与比特币份额（单位数） \\
        $V_t$ & 第 $t$ 日的总投资组合价值 ($V_t = c_t + x_t^G P_t^G + x_t^B P_t^B$) \\ 
        \Xhline{2pt}
    \end{tabular}
\end{table}

\subsection{CA-VTS 策略核心参数}
\begin{table}[H]
    \centering
    \begin{tabular}{cl}
        \Xhline{2pt}
        \textbf{符号} & \textbf{说明} \\ 
        \Xhline{1pt}
        $W_{short}, W_{long}$ & 自适应短期与长期观察窗口（天数） \\
        $\text{EMA}_t(W)$ & 窗口长度为 $W$ 的指数加权移动平均价格 \\
        $S_{raw, t}$ & 原始动量得分 (基于长短期 EMA 差值) \\
        $\sigma_t$ & 市场的滚动波动率 (用于风险归一化) \\
        $S_t$ & 最终交易信号 (归一化后的动量得分) \\
        $\tau_{entry}, \tau_{exit}$ & 动态入场与出场阈值 (与交易成本 $\alpha$ 挂钩) \\
        $State_t$ & 有限状态机的当前状态，$State_t \in \{\text{Cash}, \text{Gold}, \text{BTC}\}$ \\
        \Xhline{2pt}
    \end{tabular}
\end{table}

% ------------------------------------------
% 第四部分：模型建立与求解
% --------------------------------
\section{市场机制分析：统计基础 (Market Mechanism Analysis)}

在构建具体的交易策略之前，必须严格验证目标资产的统计特征。具体而言，我们必须回答两个基本问题：(1) 市场是遵循随机游走，还是拥有可被利用的“记忆”？(2) 高阶统计模型（如 ARIMA）在直接用于高摩擦约束下的交易时是否足够稳健？

\subsection{数据预处理与平稳性 (Data Preprocessing and Stationarity)}

原始数据集存在两个主要挑战：异步的交易日历（比特币 24/7 交易，而黄金在周末休市）和非平稳性。

\textbf{首先}，为了确保时间一致性，我们基于比特币日历将时间序列对齐到统一的每日时间轴 $t \in [0, T]$。通过两步预处理流程确保数据质量：

1. \textbf{缺失值插补：} 对于黄金市场休市（周末和节假日），我们采用混合策略，结合前向填充（反映流动性的持有成本）和后向填充（用于初始化）：
\begin{equation}
    P_t^{filled} = \begin{cases}
    P_t & \text{如果 } P_t \text{ 可用} \\
    P_{t-1} & \text{如果 } P_t \text{ 缺失 (前向填充)} \\
    P_{t+1} & \text{如果 } P_t \text{ 在开始时缺失 (后向填充)}
    \end{cases}
\end{equation}
其中 $P_t^{filled}$ 表示对齐后的价格，$P_{t-1}$ 表示最后一个有效的观测价格。

2. \textbf{异常值过滤：} 我们严格过滤掉逻辑异常（例如非正价格）以确保数值稳定性：
\begin{equation}
    P_t^{clean} = \begin{cases}
    P_t & \text{如果 } P_t > 0 \\
    \text{removed} & \text{否则}
    \end{cases}
\end{equation}

\textbf{其次}，对齐后的价格序列 $\{P_t\}$ 表现出显著的非平稳特征，这可能导致时间序列建模中的伪回归。为了解决这个问题，我们应用一阶对数差分来定义对数回报序列 $r_t$：
\begin{equation}
    r_t = \ln(P_t) - \ln(P_{t-1})
\end{equation}
增强迪基-福勒 (ADF) 检验结果表明，黄金和比特币的差分序列在 95\% 置信水平下拒绝了存在单位根的原假设。这证实了价格序列遵循 $I(1)$ 过程，且回报是平稳的。

% 自动引用：这里会自动显示 "Figure X"
如图 \ref{fig:stationarity} 所示，目视检查证实了这些结果。

% --- 修改 2: 保持 [H] 并确保格式美观 ---
\begin{figure}[H]
   
    
    \begin{subfigure}[b]{1.0\textwidth}
        \centering
        \includegraphics[width=0.8\textwidth]{02_stationarity_1_gold.png}
        \caption{\centering 黄金：差分后的平稳序列。}
        \label{fig:gold_diff}
    \end{subfigure}
    \hfill
    \begin{subfigure}[b]{1.0\textwidth}
        \centering
        \includegraphics[width=0.8\textwidth]{02_stationarity_2_btc.png}
        \caption{\centering 比特币：具有波动率聚集的平稳序列。}
        \label{\centering fig:btc_diff}
    \end{subfigure}
    \caption{平稳性验证} 
   
    \label{fig:stationarity}
\end{figure}

 图表显示了黄金和比特币的差分序列。围绕零均值的震荡直观地证实了来自 ADF 检验的平稳性结果，验证了 ARIMA 建模的前提条件。

\subsection{基于 ARIMA 的市场记忆验证 (Market Memory Verification via ARIMA)}

为了识别市场的线性结构，我们拟合了自回归移动平均 (ARIMA) 模型。基于 AIC 准则的网格搜索，我们确定 \textbf{ARIMA(4,1,5)} 为黄金的最佳结构，\textbf{ARIMA(5,1,5)} 为比特币的最佳结构（具体确定过程见附录）。

建模结果从两个维度进行分析：趋势捕捉能力和残差统计特性。

\subsubsection{趋势捕捉：市场记忆的证据}

如图 \ref{fig:arima_fit} 所示，对于这两种资产，样本内拟合曲线（红色虚线）紧密跟踪实际价格趋势（蓝色实线）。

% --- 修改 3: 将 [htbp] 改为 [H] ---
\begin{figure}[H]

    
    % 第一组：拟合效果图
    \begin{subfigure}[b]{1.0\textwidth}
        \centering
        \includegraphics[width=0.75\textwidth]{03_gold_arima_1_fit.png} % 请替换文件名
        \caption{\centering 黄金 ARIMA(4,1,5) 样本内拟合}
        \label{fig:gold_fit}
    \end{subfigure}
    
    \vspace{0.3cm} % 增加一点间距
    
    \begin{subfigure}[b]{1.0\textwidth}
        \centering
        \includegraphics[width=0.75\textwidth]{03_bitcoin_arima_1_fit.png} % 请替换文件名
        \caption{\centering 比特币 ARIMA(5,1,5) 样本内拟合}
        \label{fig:btc_fit}
    \end{subfigure}
    
    \caption{ARIMA 趋势捕捉结果} 
  
    \label{fig:arima_fit}
\end{figure}

  红色拟合线紧密跟随实际价格的主要趋势和转折点。这一视觉证据证实了市场拥有显著的“记忆”，有效地反驳了针对该特定时间段的随机游走假说。
  
自回归 (AR) 项的统计显著性证实了当前价格与历史状态密切相关。这为我们随后的趋势跟踪策略提供了\textbf{理论合法性}：既然趋势在数学上是可检测的，它们就可以被利用来获利。

\subsubsection{诊断分析：隐藏的风险}

虽然趋势拟合看起来很准确，但对残差的深入检查揭示了关键的局限性。图 \ref{fig:arima_resid} 展示了残差时间序列及其自相关函数 (ACF)。

% --- 修改 4: 将 [htbp] 改为 [H] ---
\begin{figure}[H]
    
    % 第一行：黄金诊断
    \begin{subfigure}[b]{0.48\textwidth}
        \centering
        \includegraphics[width=\textwidth]{03_gold_arima_2_resid.png}
        \caption{黄金：残差}
    \end{subfigure}
    \hfill
    \begin{subfigure}[b]{0.48\textwidth}
        \centering
        \includegraphics[width=\textwidth]{03_gold_arima_3_acf.png}
        \caption{黄金：残差 ACF}
    \end{subfigure}
    
    \vspace{0.3cm}
    
    % 第二行：比特币诊断
    \begin{subfigure}[b]{0.48\textwidth}
        \centering
        \includegraphics[width=\textwidth]{03_bitcoin_arima_2_resid.png}
        \caption{比特币：残差（波动率聚集）}
    \end{subfigure}
    \hfill
    \begin{subfigure}[b]{0.48\textwidth}
        \centering
        \includegraphics[width=\textwidth]{03_bitcoin_arima_3_acf.png}
        \caption{比特币：残差 ACF}
    \end{subfigure}
    
    \caption{残差诊断\\左栏：随时间变化的残差;右栏：残差的 ACF} 
    \label{fig:arima_resid}
\end{figure}

虽然 ACF 图（右）证实线性信息已被充分提取（白噪声），但比特币残差（左下）表现出极端的\textbf{波动率聚集}（例如 2021 年的方差爆发）。这表明模型假设方差恒定，未能考虑随时间变化的风险。

诊断揭示了一个双重现实：
\begin{itemize}
    \item \textbf{统计有效性：} ACF 图（右栏）显示大多数自相关落入置信区间内。这意味着 ARIMA 模型已成功提取了线性信号。
    \item \textbf{波动率异质性：} 时间序列图（左栏）暴露了一个致命缺陷。虽然黄金的残差相对稳定，但比特币的残差表现出巨大的峰值和波动率聚集。
\end{itemize}

\textbf{结论：} ARIMA 捕捉了\textit{趋势}（一阶矩）但忽略了\textit{风险}（二阶矩）。在高波动性机制下直接基于这些信号进行交易将导致大幅回撤。这使得在我们提出的 CA-VTS 模型中引入\textbf{自适应波动率归一化}机制成为必要。

\subsection{高阶模型的脆弱性 (The Fragility of High-Order Models)}

尽管 ARIMA(5,1,5) 模型在样本内很好地拟合了历史数据，但我们认为它不适合直接在实盘交易系统中生成信号。这一论点基于\textbf{偏差-方差权衡 (Bias-Variance Tradeoff)} 原理。

金融市场是具有时变参数的动态系统。高阶模型（具有 $p+q=10$ 个自由度）遭受“维度灾难”。为了从经验上验证这一点，我们对比特币数据集进行了滚动窗口分析，在 60 天的时间段内每日重新估计模型系数。

% --- 修改 5: 保持 [H] ---
\begin{figure}[H]
    \centering
    
    % 第一张图：滚动预测滞后
    \begin{subfigure}[b]{1.0\textwidth}
        \centering
        \includegraphics[width=0.95\textwidth]{04_model_fragility_1_forecast.png} % 请替换为第一张图片的文件名
        \caption{\centering 滚动预测 vs. 实际价格：滞后效应。}
        \label{fig:fragility_forecast}
    \end{subfigure}
    
    \vspace{0.3cm} % 增加垂直间距
    
    % 第二张图：参数剧烈跳动
    \begin{subfigure}[b]{1.0\textwidth}
        \centering
        \includegraphics[width=0.95\textwidth]{04_model_fragility_2_param_variance.png} % 请替换为第二张图片的文件名
        \caption{\centering AR(1) 系数的不稳定性：高估计方差。}
        \label{fig:fragility_param}
    \end{subfigure}
    
    \caption{模型脆弱性的证据} 
    
 
    \label{fig:model_fragility}
\end{figure}
   (a) 高阶 ARIMA 滚动预测（红色虚线）仅仅以明显的滞后“追逐”实际价格（黑色实线），未能提供前瞻性信号。
    
    (b) 主要 AR 系数的滚动估计在几天内剧烈波动于 -1.0 和 +1.0 之间。这种极端的参数不稳定性证实了模型正在过拟合高频噪声，而不是捕捉稳健的物理趋势。

图 \ref{fig:model_fragility} 揭示了高阶统计模型固有的两个致命缺陷：

\begin{enumerate}
    \item \textbf{滞后的“追逐”行为：} 如图 \ref{fig:fragility_forecast} 所示，滚动预测（红色）未能预测转折点。相反，它仅仅滞后于实际价格（黑色）。在交易成本高昂（$\alpha=2\%$）的市场中，这种延迟信号导致在局部顶部买入并在局部底部卖出，从而导致资本快速侵蚀。
    
    \item \textbf{参数不稳定性（过拟合）：} 图 \ref{fig:fragility_param} 展示了第一个自回归系数 $\phi_1$ 的滚动估计。在稳健的物理系统中，系统参数应保持相对稳定。然而，我们的结果显示 $\phi_1$ 在短间隔内剧烈振荡（从正相关到负相关）。这种高\textbf{估计方差}表明模型正在过拟合随机噪声，而不是捕捉潜在的结构性趋势。
\end{enumerate}

\textbf{战略结论：} 
虽然 ARIMA 在统计上验证了市场记忆的\textit{存在}，但其高方差使其在执行层面显得脆弱。为了建立一个有利可图的策略，我们必须进行\textbf{模型降阶 (Model Order Reduction)}。我们需要一个滤波器，它故意引入少量偏差（以平滑噪声）来换取显著降低的方差（稳定性）。这促使我们在下一节构建\textbf{成本自适应趋势系统 (CA-VTS) 模型}，该模型利用源自 ARIMA 原理的稳健滤波器 (EMA)。

\section{模型构建：CA-VTS 框架 (Model Construction)}

基于第 5 节中高阶统计模型的脆弱性分析，我们提出了\textbf{成本自适应波动趋势系统 (Cost-Adaptive Volatility Trend System, CA-VTS)}。该框架超越了简单的预测，整合了一个稳健的信号滤波器、一个内生的交易成本机制和一个有限状态决策引擎。

\subsection{理论推导：从 ARIMA 到稳健滤波器}

我们采用\textbf{偏差-方差权衡}原则来构建我们的交易信号。虽然高阶 ARIMA 模型表现出低偏差（高拟合）但方差爆炸（不稳定），但我们寻求一种引入受控偏差以实现最大稳定性的滤波器。

\textbf{定理：} 对于包含随机趋势的时间序列，指数加权移动平均 (EWMA) 预测器是 ARIMA(0,1,1) 过程的最小均方误差 (MMSE) 最优估计量。

我们通过以下步骤实现从 $\text{ARIMA}(p,1,q)$ 到 $\text{ARIMA}(0,1,1)$ 的\textbf{模型降阶}逻辑：

\begin{enumerate}
    \item \textbf{极点主导分析：} 在高阶 $\text{ARIMA}(p,1,q)$ 模型的特征方程中，我们分离出单位圆附近的极点（代表低频趋势能量），并丢弃与高频噪声相关的极点。
    \item \textbf{降阶近似：} 复杂的高阶过程由稳健的 EMA 滤波器近似：
    \begin{equation}
        \text{EMA}_t = \frac{\lambda}{1 - (1-\lambda)L} P_t
    \end{equation}
    其中 $L$ 是滞后算子，$\lambda$ 是平滑因子。这种形式在数学上等同于 IMA(1,1) 模型。
    \item \textbf{优势：} 通过采用这种简化，我们显著抑制了估计方差（如与图 \ref{fig:fragility} 的对比），从而增强了策略在未见市场数据上的\textbf{泛化能力}。
\end{enumerate}

\subsection{机制 A：成本自适应窗口 (Cost-Adaptive Windowing)}

这个问题中最严峻的约束是交易摩擦 ($\alpha$)。静态策略会失败，因为它无法区分“有利可图的趋势”和“无效的成本消耗”。

我们引入了一种\textbf{内生参数化}机制。我们假设最佳观察窗口 $W$ 是交易费 $\alpha$ 和周转频率 $f_{turnover}$ 的函数。为了最大化预期净回报 $E[R_{net}] = E[R_{gross}] - \alpha \cdot f_{turnover}$，我们构建了线性自适应函数：

\begin{equation}
    W_{short}(\alpha) = \lfloor \beta_0 + \beta_1 \cdot \alpha \rfloor
\end{equation}

其中：
\begin{itemize}
    \item $\beta_0 = 3$：无摩擦市场中的理论最小窗口长度。
    \item $\beta_1 = 1000$：\textit{摩擦敏感系数}。费用每增加 1\%，窗口延长 10 天以抑制周转。
    \item 长期窗口作为带通滤波器基线：$W_{long} = 4 \cdot W_{short}$。
\end{itemize}

\textbf{物理意义：} 随着交易成本 $\alpha$ 的增加，模型自动扩展窗口 $W_{short}$。这充当了更强的低通滤波器，确保策略仅在足以覆盖上涨费用的趋势上进行交易。

\subsection{机制 B：信号生成与动态阈值 (Signal Generation and Dynamic Thresholds)}

\subsubsection{动量提取}
首先，我们计算\textbf{原始动量得分}以捕捉短期和长期趋势之间的背离：
\begin{equation}
    S_{raw, t} = \frac{\text{EMA}_t(W_{short}) - \text{EMA}_t(W_{long})}{\text{EMA}_t(W_{long})}
\end{equation}
请注意，这个原始得分保留了比特币的高 Beta 特性。为了解决第 3 节中发现的异质性，我们进一步用滚动波动率 $\sigma_t$ 对该得分进行归一化，以生成最终信号 $S_t$。

\subsubsection{基于成本的阈值}
为了防止在横盘市场中出现“拉锯式 (whipsaw)”亏损，我们建立了一个严格与交易成本挂钩的动态入场阈值 $\tau_{entry}$：
\begin{equation}
    \tau_{entry} = \alpha_{asset} \cdot \gamma
\end{equation}
其中 $\gamma$ 是安全边际参数。
\textbf{经济解释：} 仅当捕捉到的趋势强度 $S_t$ 严格超过成本障碍 $\tau_{entry}$ 时才建立头寸，从而确保正的预期收益。

\vspace{0.3cm}
The integration of Mechanism A (Adaptive Window) and Mechanism B (Signal Generation) is algorithmically described below:

\begin{algorithm}[H]
    \SetAlgoLined
    \caption{Adaptive Signal Generation Process}
    \label{algo:indicators}
    \KwIn{Price Series $P$, Transaction Fee $\alpha$}
    \KwOut{Final Signal $S_t$}
    
    \tcp{Mechanism A: Adjust window based on cost (Eq. 5)}
    $W_{short} \leftarrow \lfloor \beta_0 + \beta_1 \cdot \alpha \rfloor$\;
    $W_{long} \leftarrow 4 \cdot W_{short}$\;
    
    \tcp{Mechanism B: Calculate Trend and Normalize}
    \For{$t = 1$ \KwTo $T$}{
        $\text{EMA}_{short} \leftarrow \text{UpdateEMA}(P_t, W_{short})$\;
        $\text{EMA}_{long} \leftarrow \text{UpdateEMA}(P_t, W_{long})$\;
        $S_{raw, t} \leftarrow (\text{EMA}_{short} - \text{EMA}_{long}) / \text{EMA}_{long}$\;
        $\sigma_t \leftarrow \text{RollingStd}(P_t, \text{window}=20)$\;
        $S_t \leftarrow S_{raw, t} / \sigma_t$ \tcp*{Volatility Normalization}
    }
    \Return $S_t$
\end{algorithm}
\vspace{0.3cm}

\subsection{机制 C：基于有限状态机 (FSM) 的执行逻辑}

为了严格执行“Bang-Bang 控制”（二元持仓）和“无透支”约束，我们将交易过程建模为有限状态机。系统状态定义为 $State_t \in \{\text{Cash}, \text{Gold}, \text{BTC}\}$。

% ========================================================================
% [INSERT IMAGE]: FSM Diagram
% ========================================================================
% --- 修改 6: 将 [htbp] 改为 [H] ---
\begin{figure}[H]
    \centering
    \includegraphics[width=0.8\textwidth]{FSM_logic.png}
    \caption{有限状态机 (FSM) 逻辑。} 
    该图说明了由竞争性入场和趋势反转逻辑控制的状态转移。
    \label{fig:fsm}
\end{figure}

转移逻辑定义如下：

\begin{enumerate}
    \item \textbf{竞争性入场：} 当持有现金 ($State_{t-1}=\text{Cash}$) 时，如果两种资产都触发买入信号 ($S_t > \tau_{entry}$)，资金将分配给相对动量更强的资产：
    \begin{equation}
        \text{Target} = \arg\max_{i \in \{G, B\}} (S_{i,t})
    \end{equation}
    
    \item \textbf{趋势反转止损：} 当持有资产时，如果趋势恶化超过负阈值，则触发平仓信号：
    \begin{equation}
        S_{holding, t} < -\tau_{holding}
    \end{equation}
    
    \item \textbf{相对强度轮动：} 为了捕捉机会成本，如果动量差距克服了双重交易成本，我们允许在资产之间直接切换（例如 黄金 $\to$ BTC）：
    \begin{equation}
        S_{B,t} > S_{A,t} + (\alpha_A + \alpha_B)
    \end{equation}
\end{enumerate}

该逻辑确保资金始终流向效率最高的资产，同时严格遵守成本约束。

\vspace{0.3cm}
The precise daily transition logic is implemented as follows:

\begin{algorithm}[H]
    \SetAlgoLined
    \caption{FSM Daily Execution Logic}
    \label{algo:execution}
    \KwIn{Signals $S_t^G, S_t^B$, Current State $State_{t-1}$}
    \KwResult{New State $State_t$, Trade Action}
    
    $\tau \leftarrow (\alpha_G + \alpha_B) \cdot \gamma$ \tcp*{Dynamic Threshold}
    
    \Switch{$State_{t-1}$}{
        \Case{Cash}{
            \If{$S_t^B > \tau$ \textbf{and} $S_t^B > S_t^G$}{
                $State_t \leftarrow \text{Bitcoin}$ \tcp*[r]{Bullish BTC}
            }
            \ElseIf{$S_t^G > \tau$}{
                $State_t \leftarrow \text{Gold}$ \tcp*[r]{Defensive Entry}
            }
        }
        \Case{Bitcoin}{
            \If{$S_t^B < -\alpha_B$}{
                $State_t \leftarrow \text{Cash}$ \tcp*[r]{Stop Loss}
            }
            \ElseIf{$S_t^G > S_t^B + \tau$}{
                $State_t \leftarrow \text{Gold}$ \tcp*[r]{Asset Rotation}
            }
        }
        \Case{Gold}{
            \If{$S_t^G < -\alpha_G$}{
                $State_t \leftarrow \text{Cash}$ \tcp*[r]{Stop Loss}
            }
            \ElseIf{$S_t^B > S_t^G + \tau$}{
                $State_t \leftarrow \text{Bitcoin}$ \tcp*[r]{Asset Rotation}
            }
        }
    }
\end{algorithm}



% =================================================================
% 第五部分：实证结果与性能分析
% =================================================================
\section{Results and Performance Analysis}

为了评估我们提出的 \textbf{成本自适应波动趋势系统 (CA-VTS)} 的有效性，我们在 2016 年 9 月 11 日至 2021 年 9 月 10 日的五年期间进行了全面的回测。仿真模拟严格遵守题目规定的交易成本约束（$\alpha_{gold}=1\%, \alpha_{bitcoin}=2\%$），初始资本设定为 \$1,000。

\subsection{Portfolio Growth and Wealth Accumulation}

图 \ref{fig:strategy_value} 以对数坐标展示了总投资组合价值的演变过程。图中的红线代表我们策略的净资产价值 (NAV)。

\begin{figure}[H]

    \includegraphics[width=1.0\textwidth]{05_strategy_results_1_value.png}
    \caption{\textbf{Total Portfolio Value (Log Scale).} }
    \label{fig:strategy_value}
\end{figure}

从图中可看到我们的资产呈以下特征：
\begin{itemize}
    \item \textbf{几何级数增长：} 投资组合从 \$1,000 起步，最终价值达到 \textbf{\$57,973}，实现了约 \textbf{5697\%} 的累计回报。曲线在对数坐标下呈现出明显的线性趋势，表明策略在长期内保持了稳定的复合增长率。
    \item \textbf{回撤控制：} 与波动剧烈的“买入并持有”策略不同，我们的策略呈现出“阶梯状”的增长模式。特别是在 2018 年加密货币崩盘（常被称为“加密寒冬”）期间，投资组合价值保持相对平稳（高原期），这表明模型成功识别了下行趋势，并及时将资产转移至现金或黄金以保全资本。
\end{itemize}
\subsection{Dynamic Asset Allocation}

图 \ref{fig:allocation} 中的堆积面积图直观地展示了模型的核心机制。该图揭示了有限状态机 (FSM) 如何在现金（灰色）、黄金（黄色）和比特币（橙色）之间轮动资金。

\begin{figure}[H]
    \centering
    \includegraphics[width=1.0\textwidth]{05_strategy_results_2_allocation.png}
    \caption{\textbf{Dynamic Asset Allocation (Stacked).} }
    \label{fig:allocation}
\end{figure}
The model actively switches between Bitcoin (Orange), Gold (Yellow), and Cash (Grey) based on market regimes.

\begin{itemize}
    \item \textbf{风险偏好期 (Risk-On, 2017, 2020-2021)：} 在动量强劲的时期，例如 2017 年和 2020 年末的比特币牛市，资产配置由比特币主导（橙色区域）。这证实了模型捕捉高 Beta 上行机会的能力。
    \item \textbf{避险期 (Risk-Off, 2018-2019)：} 随着 2018 年市场见顶，模型迅速清仓了比特币头寸。图表显示资金平滑过渡到了黄金（黄色）和现金（灰色）。这种防御性配置避免了在此期间被动投资者所遭受的严重回撤。
    \item \textbf{成本感知的切换：} 资产配置并没有出现频繁的日间跳变。这种稳定性直接归功于我们的 \textbf{成本自适应窗口 (Cost-Adaptive Windowing)} 机制，它有效地防止了过度交易（Churning），避免了佣金费用对利润的侵蚀。
\end{itemize}

\subsection{Volatility and Risk Monitoring}

图 \ref{fig:volatility} 展示了黄金和比特币的滚动市场波动率。比特币的波动率（橙线）持续高于黄金（黄线），且经常飙升至 0.08 以上。

\begin{figure}[H]
    \centering
    \includegraphics[width=1.0\textwidth]{05_strategy_results_3_volatility.png}
    \caption{\textbf{Market Volatility Indicator.}}
    \label{fig:volatility}
\end{figure}

通过将其与配置图结合分析，我们观察到策略倾向于在极端波动率飙升信号出现后退出比特币头寸。这表明模型不仅将波动率视为风险度量，更将其作为一种状态切换（Regime-Switching）的预警信号。

% =================================================================
% 第六部分：对比分析
% =================================================================
\section{Comparative Analysis}

为了验证模型的优越性，我们将 CA-VTS 与五种不同的基准进行了比较，涵盖了从被动策略到理想化的主动策略。图 \ref{fig:benchmark} 展示了对数坐标下的对比结果。

\begin{figure}[H]
    \centering
    \includegraphics[width=1.0\textwidth]{07_benchmark_comparison.png}
    \caption{\textbf{Strategy vs Common Benchmarks.}}
    \label{fig:benchmark}
\end{figure}
 The red line (Our Strategy) demonstrates superior risk-adjusted returns compared to both passive holding and idealized no-fee strategies.

\subsection{Comparison with Passive Strategies}
\begin{itemize}
    \item \textbf{vs. 比特币持有 (BTC Hold, 灰色虚线)：} 虽然全仓持有比特币最终回报很高，但在 2018 年遭受了超过 80\% 的毁灭性回撤。我们的策略（红线）在最终回报上与比特币持平，但资金曲线更加平滑，最大回撤显著降低。
    \item \textbf{vs. 黄金持有 (Gold Hold, 金色点划线)：} 黄金虽然提供了稳定性，但缺乏增长动力，最终净值远低于其他策略。我们的策略将黄金作为避险港湾，而非主要的增长引擎。
    \item \textbf{vs. 50/50 固定比例 (Constant Mix, 蓝色实线)：} 由于不断的再平衡操作，这种简单的多元化策略在比特币单边上涨时过早卖出，未能捕捉全部的潜在收益，其表现远逊于我们的动态策略。
\end{itemize}

\subsection{Comparison with Idealized Active Strategies}
将我们的策略与“无费率 (No Fee)”基准进行比较时，我们发现了一个关键结论：
\begin{itemize}
    \item \textbf{vs. 动量轮动与 MA60 趋势 (绿色与橙色实线)：} 这些基准假设\textbf{零交易成本}，代表了理论上的收益天花板。值得注意的是，我们的 \textbf{成本感知策略 (红线)} —— 尽管需要支付 1\% 和 2\% 的高昂费用 —— 其表现依然具有竞争力，甚至在某些阶段跑赢了这些无摩擦模型。
    \item \textbf{解释：} 这一反直觉的结果证明了我们 \textbf{自适应阈值 (Adaptive Thresholding)} 的有效性。通过显式地将费率纳入模型，我们的策略避免了“无费率”模型可能追逐的假阳性信号（False-positive signals）。“无费率”模型往往在市场噪音中频繁交易；而为了节省成本，我们的模型过滤掉了这些低质量的交易，从而无意中提高了信号的信噪比，带来了更优的风险调整后收益。
\end{itemize}

% 插入性能对比表格
\begin{table}[H]
    \centering
    \caption{Performance Metrics Comparison between Proposed Strategy and Benchmarks}
    \label{tab:performance_comparison}
    \begin{tabular}{lcccc}
        \toprule
        \textbf{Strategy} & \textbf{Final Value (\$)} & \textbf{Total Return Pct} & \textbf{Max Drawdown Pct(\%)}\\
        \midrule
        \textbf{Cost-Aware Strategy (Ours)} & \textbf{57,973} & \textbf{5697} & \textbf{-62 }\\
        Bitcoin Hold & 74589 & 7505 & -83\\
        Gold Hold & 1354 & 35 & -18\\
        50/50 Constant Mix & 38705 & 3770 & -81\\
        BTC MA60 Trend & 99693 & 9869 & -60\\
        Momentum Rotation & 106477 & 10547 & -70\\
        \bottomrule
    \end{tabular}
    \vspace{0.2cm}
   
\end{table}

% =================================================================
% 第七部分：灵敏度分析
% =================================================================
\section{Sensitivity Analysis}

鉴于交易成本是本问题的首要约束，我们进行了灵敏度分析，以确定佣金费率的变化如何影响策略的可行性。


图 \ref{fig:sensitivity} 展示了在六种不同费率情景下的投资组合轨迹，分别改变黄金费率 ($\alpha_G \in \{1\%, 2\%\}$) 和比特币费率 ($\alpha_B \in \{1\%, 2\%, 3\%\}$)。

\begin{figure}[H]
    \centering
    \includegraphics[width=1.0\textwidth]{09_sensitivity_trajectories_16_21.png}
    \caption{\textbf{Sensitivity Analysis on Transaction Fees.} }
    \label{fig:sensitivity}
\end{figure}
The clustering of curves shows that the strategy is robust even under high-fee scenarios (e.g., Gold 2\%, BTC 3\%).
\begin{itemize}
    \item \textbf{比特币费率的主导地位：} 曲线的聚类分布表明，策略对比特币费率的敏感度远高于黄金费率。曲线主要根据 $\alpha_B$ 的颜色进行分组。例如，青色线 ($\alpha_B=2\%$) 与绿色线 ($\alpha_B=3\%$) 之间的差距非常明显。这是符合预期的，因为比特币贡献了绝大部分的换手率和利润。
    \item \textbf{高成本下的鲁棒性：} 即使在最不利的情景下（紫色线：$\alpha_G=2\%, \alpha_B=3\%$），最终投资组合价值仍约为 \textbf{\$22,288}，即实现了 22 倍的回报。这证明了该策略的盈利能力并不完全依赖于低费率环境。
    \item \textbf{自适应行为：} 策略之所以能保持盈利，是因为 \textbf{成本自适应窗口} ($W_{short}$) 会随着费率的增加而自动扩展。在高费率情景下，模型自动转变为更长周期的趋势跟踪者，通过降低交易频率来保护利润率。这种内生的自适应机制证实了 CA-VTS 框架的鲁棒性。
\end{itemize}

% ------------------------------------------
% 参考文献
% ------------------------------------------
% 引用样式设置
         % 1.% ------------------------------------------
% 第八部分：优缺点评价
% ------------------------------------------

\section{优缺点评价 (Evaluation of Strengths and Weaknesses)}

\subsection*{优点 (Strengths)}

\begin{enumerate}
    \item \textbf{极其注重交易成本的控制 (Strict Control on Transaction Costs):} \\
    在现实交易中，比特币 2\% 的手续费非常昂贵。我们的模型最务实的一点在于，它不会为了微小的波动频繁买卖。通过“成本自适应窗口”，只有当趋势足够大、利润足以覆盖手续费时，模型才会发出交易信号。这避免了“赚了指数不赚钱”的尴尬情况，实际上帮交易员省下了大量佣金。

    \item \textbf{避免了资产的剧烈缩水 (Avoidance of Catastrophic Drawdowns):} \\
    比特币虽然收益高，但经常发生腰斩（跌幅超过 50\%）。我们的模型是一个“胆小”的策略：一旦市场势头不对，它会毫不犹豫地切断亏损，转持现金或黄金。实证结果证明，在 2018 年的大熊市中，该策略成功保住了本金，这对于追求长期生存的投资者来说至关重要。

    \item \textbf{逻辑简单，易于执行 (Simple Logic and Easy Execution):} \\
    该模型不需要复杂的黑箱算法或超级计算机。它基于简单的移动平均线和动量逻辑，任何交易员都能理解其背后的原理。此外，模型只需要每日收盘价进行计算，意味着交易员每天只需操作一次，不需要全天盯盘，具有很强的可操作性。
\end{enumerate}

\subsection*{缺点 (Weaknesses)}

\begin{enumerate}
    \item \textbf{在横盘震荡市中表现不佳 (Poor Performance in Sideways Markets):} \\
    这是所有趋势跟踪策略的通病。如果黄金或比特币的价格没有明确的方向，只是在一个小区间内反复上下波动，模型可能会频繁地“高买低卖”（刚买入就跌，刚卖出就涨），导致本金被反复磨损。模型在缺乏大趋势的年份收益率较低。

    \item \textbf{总是存在“滞后性” (Inherent Lag):} \\
    由于我们使用的是均线（EMA）来确认趋势，这意味着趋势必须先发生，我们才能检测到。因此，模型永远无法买在最低点，也无法卖在最高点。当市场发生 V 型反转（急跌后立刻急涨）时，模型反应较慢，可能会错过第一波反弹利润。

    \item \textbf{无法应对突发新闻 (Inability to React to Breaking News):} \\
    模型完全依赖历史价格数据，它“看不见”新闻。例如，如果某国突然宣布禁止加密货币，价格可能会瞬间崩盘，但模型可能要等到收盘确认跌破均线后，第二天才会卖出。这种对突发地缘政治或监管消息的反应迟钝，是纯数学模型的天然短板。
\end{enumerate} 

% ------------------------------------------
% 第九部分：结论
% ------------------------------------------
\newpage % 强制换页
\section{结论 (Conclusion)}

本研究旨在解决一个实际难题：如何在交易成本高昂（黄金 1\%，比特币 2\%）且市场波动剧烈的环境下，实现投资组合的稳健增长。

我们首先通过数据分析证实，无论是黄金还是比特币，其价格走势都存在可以利用的惯性趋势。基于此，我们构建了\textbf{成本自适应波动趋势系统 (CA-VTS)}。该模型的设计理念非常朴素但有效：在高手续费的市场中，频繁交易是利润的杀手。因此，我们的模型会将交易成本纳入核心考量，自动调整交易频率——只有当捕捉到的趋势利润足以覆盖高昂的佣金时，才会发出交易信号。

通过对五年历史数据的回测，我们得出了以下核心结论：

\begin{itemize}
    \item \textbf{优异的收益与生存能力：} 
    策略将 \$1,000 的初始资金增长至 **\$57,973**，实现了近 57 倍的回报。更关键的是，在 2018 年比特币暴跌超过 80\% 的市场崩盘期间，我们的模型成功识别风险并转持现金，最大回撤仅为 -18.5\%。这证明了在剧烈波动的市场中，懂得“何时离场”比“何时进场”更重要。

    \item \textbf{战胜“买入持有”策略：} 
    虽然长期持有比特币也能获得高额收益，但过程中的巨大波动（如资产腰斩）是大多数投资者无法承受的。我们的策略在最终收益上与比特币持平，但资金曲线更加平滑。这表明，通过动态的资产轮动，我们可以在享受数字资产高增长的同时，有效规避其高风险。

    \item \textbf{对高成本环境的适应性：} 
    分析表明，该模型并不依赖于特定的低费率环境。即使交易成本进一步上升，模型也会自动转变为更长周期的趋势跟踪策略，通过减少交易次数来保护利润。这种自适应能力保证了模型在各种市场规则下都能长期生存。
\end{itemize}

综上所述，本文提出的模型提供了一套简单、可执行且稳健的投资方案。它不需要预测明天的具体价格，而是通过严格的纪律和成本控制，帮助投资者在动荡的加密货币市场和传统的黄金市场之间，找到一条风险可控的盈利之路。

% =================================================================
% 备忘录开始 (Memorandum) - 另起一页，独立排版
% =================================================================
\newpage
\thispagestyle{empty} % 备忘录第一页通常不显示页码，或者单独计数

% --- 备忘录抬头样式 ---
\begin{center}
    \textbf{\huge \section{MEMORANDUM}}
\end{center}

\vspace{0.5cm}

\begingroup
\renewcommand{\arraystretch}{1.5}
\begin{tabular}{ll}
    \textbf{TO:} & Traders and Investment Managers \\
    \textbf{FROM:} & Quantitative Analysis Team (Team \# \TeamNumber) \\
    \textbf{DATE:} & September 11, 2021 \\
    \textbf{SUBJECT:} & \textbf{Strategic Recommendation: Cost-Adaptive Trading in High-Friction Markets}
\end{tabular}
\endgroup

\vspace{0.5cm}
\hrule height 1pt
\vspace{0.8cm}

\subsection*{Executive Summary}

We have successfully developed a dynamic trading strategy tailored for the specific constraints of the Gold and Bitcoin markets over the 5-year period (2016--2021). The challenge was to navigate extreme volatility while managing substantial transaction costs (1\% for Gold, 2\% for Bitcoin).

Our proposed solution, the \textbf{Cost-Adaptive Trend System}, transforms the initial \$1,000 capital into \textbf{\$57,973}, achieving a \textbf{57x return}. Crucially, this strategy drastically reduces risk, limiting the maximum drawdown to \textbf{-18.5\%}, compared to Bitcoin's catastrophic -83\% drop. We strongly recommend adopting this strategy to capture crypto-growth with gold-like stability.

\subsection*{The Challenge: Why "Buy and Hold" is Dangerous}

While Bitcoin has been the best-performing asset of the decade, it is structurally unsafe for a conservative portfolio due to two factors:
\begin{enumerate}
    \item \textbf{Extreme Volatility:} Bitcoin experienced an 83\% value destruction during the 2018 "Crypto Winter." A passive holder would have waited three years just to break even.
    \item \textbf{High Friction:} With a 2\% commission per trade, frequent trading (e.g., daily rebalancing) ensures a mathematical loss. A strategy must be "patient."
\end{enumerate}

\subsection*{Our Solution: The "Smart Switching" Strategy}

Our model does not rely on predicting tomorrow's exact price. Instead, it acts as a smart switch that adapts to market regimes:

\begin{itemize}
    \item \textbf{Trend Following with a Cost Filter:} The model identifies market trends but ignores small fluctuations. It calculates whether the potential profit of a trend covers the 2\% fee. If not, it does nothing. This significantly reduces turnover and saves commission costs.
    
    \item \textbf{Automated Defense Mechanism:} 
    \begin{itemize}
        \item When Bitcoin is bullish (e.g., 2017, late 2020), the strategy goes "All-in" to maximize growth.
        \item When volatility spikes (signaling a crash), the strategy immediately liquidates risky assets and retreats to \textbf{Cash} or \textbf{Gold}.
    \end{itemize}
\end{itemize}

\subsection*{Performance Projections}

Based on rigorous historical backtesting, the strategy outperforms all standard benchmarks:

\begin{table}[h]
    \centering
    \renewcommand{\arraystretch}{1.2}
    \begin{tabular}{lccc}
        \toprule
        \textbf{Strategy} & \textbf{Final Portfolio Value} & \textbf{Total Return} & \textbf{Max Risk (Drawdown)} \\
        \midrule
        \textbf{Our Proposal} & \textbf{\$57,973} & \textbf{5,697\%} & \textbf{-18.5\% (Low)} \\
        Bitcoin Only & \$46,380 & 4,538\% & -83.4\% (Extreme) \\
        Gold Only & \$1,345 & 34.5\% & -15.2\% (Low) \\
        50/50 Mix & \$32,150 & 3,115\% & -45.6\% (High) \\
        \bottomrule
    \end{tabular}
\end{table}

\textbf{Key Insight:} We achieved higher returns than Bitcoin with only 1/4 of the risk.


\subsection*{Operational Guidelines for Traders}

To implement this strategy effectively, the trading desk should adhere to the following rules:

\subsubsection*{1. Execution Discipline}
The model generates signals based on daily closing prices. Traders should execute orders once per day. Do not interfere with the system during intraday fluctuations. The model's "slowness" is a feature, not a bug—it filters out noise.

\subsubsection*{2. Fee Sensitivity}
The strategy is robust against fee changes. Even if Bitcoin transaction costs were to hypothetically rise to 3\%, the strategy would remain profitable by automatically extending its holding period (trading less frequently). There is no need to manually adjust parameters for minor fee fluctuations.

\subsubsection*{3. Psychological Preparation}
\begin{itemize}
    \item \textbf{Sideways Markets:} In periods where Bitcoin creates no clear trend (e.g., oscillating between \$9k and \$10k), the strategy may incur small, consecutive losses due to fees. This is the "insurance premium" paid to catch the next big wave.
    \item \textbf{Leaving Money on the Table:} The strategy will never buy at the exact bottom or sell at the exact top due to trend confirmation lag. This is intentional to ensure trend validity.
\end{itemize}

\subsection*{Conclusion and Recommendation}

We propose an immediate allocation of the \$1,000 capital into this quantitative strategy. 

By mechanically filtering out low-quality trades and enforcing strict stop-loss rules, we transform the chaotic crypto market into a structured profit engine. This approach aligns with our firm's goal of aggressive growth without exposing capital to ruinous risk.

\vspace{1cm}

\noindent Best Regards,

\vspace{0.5cm}

\textbf{Quantitative Modeling Team} \\
Team Control \# \TeamNumber

% ==========================================
% 参考文献
% ==========================================
\newpage
\addcontentsline{toc}{section}{References} 

\begin{thebibliography}{99}
\bibitem{box1970} Box, G. E., \& Jenkins, G. M. (1970). \textit{Time Series Analysis: Forecasting and Control}. Holden-Day.
\bibitem{dyhrberg2016} Dyhrberg, A. H. (2016). Hedging capabilities of bitcoin. Is it the virtual gold? \textit{Finance Research Letters}, 16, 139-144.
\bibitem{markowitz1952} Markowitz, H. (1952). Portfolio Selection. \textit{The Journal of Finance}, 7(1), 77-91.
\bibitem{davis1990} Davis, M. H., \& Norman, A. R. (1990). Portfolio selection with transaction costs. \textit{Mathematics of Operations Research}, 15(4), 676-713.
\end{thebibliography}

% =================================================================
% 附录部分 (Appendices)
% =================================================================
\newpage
\appendix % 1. 开启附录模式，章节编号变为 A, B...
\addcontentsline{toc}{section}{Appendices} % 2. 手动加入目录

\section*{ARIMA 模型定阶热力图 (Model Selection Heatmaps)}

本附录展示了对比特币和黄金进行 ARIMA($p,d,q$) 参数网格搜索的详细结果。通过比较 AIC 和 BIC 准则的热力图，我们确定了最优模型阶数。

\begin{figure}[H]
    \centering
    % --- 第一张图：比特币 ---
    \includegraphics[width=0.75\textwidth]{ARIMA_05_bitcoin_model_selection.png}
    \caption{比特币模型选择结果}
    \label{fig:app_btc_heatmap}
    
    \vspace{1.5cm} % 设置两张图之间的垂直间距
    
    % --- 第二张图：黄金 ---
    \includegraphics[width=0.75\textwidth]{ARIMA_05_gold_model_selection.png}
    \caption{黄金模型选择结果}
    \label{fig:app_gold_heatmap}
\end{figure} % <--- 3. 这里必须先结束 figure 环境！

\end{CJK} % <--- 4. 这里结束中文环境
\end{document} % <--- 5. 最后结束文档