import base64
import io
import logging
import math
import time
from typing import Any

try:
    from PIL import Image
    HAS_PILLOW = True
except ImportError:
    Image = None
    HAS_PILLOW = False

log = logging.getLogger(__name__)

WM_48_B64 = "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"
WM_96_B64 = "iVBORw0KGgoAAAANSUhEUgAAAGAAAABgCAIAAABt+uBvAAAfrElEQVR4nJV9zXNc15Xf75zXIuBUjG45M7GyEahFTMhVMUEvhmQqGYJeRPTG1mokbUL5v5rsaM/CkjdDr4b2RqCnKga9iIHJwqCyMCgvbG/ibparBGjwzpnF+bjnvm7Q9isU2Hj93r3nno/f+bgfJOaZqg4EJfglSkSXMtLAKkRETKqqRMM4jmC1Z5hZVZEXEylUiYgAISKBf8sgiKoqDayqIkJEKBeRArh9++7BwcHn558/+8XRz//30cDDOI7WCxGBCYCIZL9EpKoKEKCqzFzpr09aCzZAb628DjAAggBin5UEBCPfuxcRiIpIG2+On8TuZ9Ot9eg+Pxt9+TkIIDBZL9lU/yLv7Czeeeedra2txWLxzv948KXtL9WxGWuS1HzRvlKAFDpKtm8yGMfRPmc7diVtRcA+8GEYGqMBEDEgIpcABKqkSiIMgYoIKQjCIACqojpmQ+v8IrUuRyVJ9pk2qY7Gpon0AIAAJoG+8Z/eaGQp9vb2UloCFRWI6igQJQWEmGbeCBGI7DMpjFpmBhPPBh/zbAATRCEKZSgn2UzEpGyM1iZCKEhBopzq54IiqGqaWw5VtXAkBl9V3dlUpG2iMD7Yncpcex7eIO/tfb3IDbu7u9kaFTv2Xpi1kMUAmJi5ERDWnZprJm/jomCohjJOlAsFATjJVcIwzFgZzNmKqIg29VNVIiW2RkLD1fGo2hoRQYhBAInAmBW/Z0SD9y9KCmJ9663dVB8o3n77bSJ7HUQ08EBEzMxGFyuxjyqErwLDt1FDpUzfBU6n2w6JYnRlrCCljpXMDFUEv9jZFhDoRAYo8jDwMBiVYcwAYI0Y7xuOAvW3KS0zM7NB5jAMwdPR/jSx77755ny+qGqytbV1/fr11Oscnph+a1PDqphErjnGqqp0eYfKlc1mIz4WdStxDWJms8+0IITdyeWoY2sXgHFalQBiEClctswOBETqPlEASXAdxzGG5L7JsA/A/q1bQDEkAoAbN27kDbN6/1FVHSFjNyS3LKLmW1nVbd9NHsRwxBCoYaKqmpyUREl65IYzKDmaVo1iO0aEccHeGUdXnIo4CB+cdpfmrfHA5eVlEXvzdNd3dxtF4V/39/cFKujIJSIaWMmdReqFjGO2ZpaCUGRXc1COvIIOhbNL3acCQDb2Es5YtIIBI3SUgZw7Ah1VBKpQmH0RlCAQ81noVd16UnKMpOBa93twRbvx9t5ivnC1MQ4Rwaxsd7eyu36wUQzkxDMxmd9Rl6uxyaU+du6/sEBERkMrUmSgY97DyGN7pwlc4UqUuq1q0Cgi6LlrHtY0yNQnv5qMZ/23iHexf/OmhXr5ajZycHC/oklqsT1BAYK1lxy/RtCUNphW0uDCZUdJP3UBCgAwmEYVoiEBmyBEauFJ0w4JnGdWSvCHJHK5TimY3BW5hUqNnoxpNkYiWuzM927sdWakjUfXd3cX83mMzBVcRaAGgo0wOA5YvGZdiMjo5sZEA4NLMK2SKAZpumZDViWMgBjgFoHXq0p7YpberAgA5iC0iMgF7r4fKX/nZDSmqvfu3attrne0f+tWCsmxdhhSlao/yp5SkZkpoj6dtN/rshANptFVfZgtsHAJSKYmREqkDNWxSYM5GjWvpIAoGIJIgkR1lPBrEQCqQiwzM91G+ACGYLHz+q39W5UlTkC5c/f2nWvXrjnQBLKk3WlkdqRQESIGKPwdjxp4Fw4XmaVYKKUQqKE+GEqw4COIIZHwYqkpqtpsLeJOs50ItFpgYoJJL1Dl74lEoobLChbqARiGYX9/XzHV3OzU/tza2rp7925VE44rlcJlTi2VqcplXWeQMfVTmg63Cak+UIIXVQXzbHAzjywnHhsQTtSkoapE3GJiu6Tpp/VYs1PjkcHBl+c7+/v7BKoaQ2SOCCDNb27fuX1t65qJmgYWBIIw0eDphRJM8lr426ROMABSQs3FwAB5EDMMM+ZZlXc+gprFQDnMm2salYFGdQEosU+2aFmuMdX+ybdM8kb3/YP788WihUONJiViTVgnbG9/6c7du0Q0ljCKIoJvFBY3VEU2USuQELdMkJhNhKZiGmlTY5CZTyZyImLGLlBNpRUikKmRB2/mHUM7Mj50iYWXcUMI6YmKBX47Ozs3b36jKg4oYgKFNUupWap3bt+Z7+xYDigiSiygcRyppNkM0lHM1ZICMjJUVCz4NtlbVcfZqgohHaEQwUgtlyoYJ9KKT6lKIpLp/LpbMV3wBKIm0OKZoaq/raOM/3qJgkQUEj44OLCRh4ynvjLU2f/c3tp68OBBakcx2FYkMDmJiNmIB3PULjT1j7ciQKnxXQ2UeBgYUHMzAEQvFSNYlYQwQFrEGVA1dE2IQERMAgMEYjCRDzPPKmX2+e0be/vfuBkKktgIoqaGwbMmmL29vTff3I1xewUqC0Cq5nOK6TFqrquqyqoOUi11hPnZsUV8FLHiQAxRRoG0asNExMNg+XdVv57TbQAWR4hLz6Dh0kJEVU0LB/BO6MJEObuakY2td3Hvfvfd7e1t6omMyAUAtBaOyxUm1hHfY5NbwBClC2Sg51qmYJANzx2JjtAxogZk7uspj3PNQx6DYCJmmmkEqESkKqZlKfaDeweL+VxrvFwGktwBoAnU4c4W88X9gwNS8TqBR+3+UGW4KQcR7GGyorcIhyKnETAzgxkDqZKKoZiqZNbUkm/K8K5wfRIUVAiotfcUiKpSqwB6Vqnq6PPVr3713r17zfLXL+rvR9ICdSC/ffvO7u51J52b+mdklLDNnNoRH/q6lUZoHmQjm2UmzUpGhElehIZ0fHE8F4XoQDOGFRXJ80e28iKrEmGQEYl/RMqzGZhFHC/mX955/72/s8jMR7+RR21U8bV9DA159913t7f/HdEAZVI2s4o40Avno14Gs9j9aY1CGth7nsjMEX+LYIQQKUcVqahAKkhyN0EhYajoUfMpLWpwf+/Ba7mDg4OD+c7CzCgUr5MwjCkGF9IqCl0pjTBfLL77ne8YiQ0uu8C6hdfVRWRMv24Wlo4F9Gg+Q0RliqMRMdjT1fWYfKxCmDcBj1kAWADmwAYmZfMCYFXC3x7cu7l/s3aSvxQgTutWr5umi4sPYWoAsHdj787f3CZS1bFiykAzCBGxjKo0jIFKqqPIZdR61GZZmBkggM39JdYyD9mmiLAqVDDhKFFXh88Xwr6iqoQWQVRWpg4CgOj169cP7h1URdCsKJKDVGOcexxMwoCJur3zzjtvvvlmEWpTZx3B/BplfBQSjVG0cC+RyzNEbSqGzPtIiSnQziom7AVgcJ+2mYoSaPAqTxbx3PGJVtS3Mtt8/vr7f/felWijUFFMHFpGiRWzC2Db9f7777/++rwW5y/FFEqho1uHKBMDnGhrHj39jE8ujqqqIMdsq4VZENfGU6UBQGS0e7XMXJ9J866/VTNphkB3dnYePny4tbVV360aMf1btUEzrX3f5+vb29sPH364mM9TZw1rndpWq3HK1wsAOQoeuijRO7Q2lUSQDlut7mPqbNZYp5KJyGZfqjVx5Htl1ghgnr8+//B7Hy4WiylrvK3yO3lAoLCyyENexdT54vXvffi9+Zd3krzWPCmjhoJUw+6cNVNVUlYlJcEwad7wNN8n8vpGIr/VSqg9AAf5Rk1KI8DbMkVsb29/+DC4c7U77741gK55WSIRNXY2ZbTocbH44IMPtra2mNnTV3fBha/FRyNYv0mp1+4ARAOriAXDSqIK5kEtrFQwD5k0O/sJsNS5xARtxYUCTPPXd95/7/2v/sc3oo/SNSHgxP5qk/QETy+d1sI4f4DQyiB5RwFguVz94B9+sFwumVkuPd2hCBpVRxXYDGiUotlm7pQ8MRAoiAY0F6SjqcXANjBVtaUtEQwrs8fvlgTGMwT48pc6Z5D8ev311x9++HA+n1OIpDGIHEpy6M6g6uJTa6x8BlKrqCO8WyffxrXVavXo0aPVapVZVap/zBrYSNtnJWmCV62fAZByA+nIGxiIUiBskYy7ZGtLCb5GoiS3KOoa3FkAJXGpHrrVEBUTPbcgsY83jF+K9dpspmz+13w+//Dhhzs7O4YGCYh1MqrhdLzV1i6VycUasvgaEcN80ybEjBUNHDBkDnxQ7bhjgsolI2+99dZ77723tbUVaw7Mhf8lFxUdydBR+/trPKJ4CsD5+fnHH398dnZm34dTK1ojwp57kJJHaomzFafYqoLD7Jqqyviv5iOTQV3oSMX02yxeV/S8fef2tx98GxvB7y+6NvJigkf9Y+Ytar+Hh4eHP3uao1ARtnRd1Tz1RschyGURREQDzVSViGeqHllVDVJV046CTVZAaBUr++e1115799139/b2/oIB/5nf+3dmlpFuxFfUMwW9ChyfHB8+fbparXzsANEACKACxxq7HD3JEk57nckKzRRrEOr0rk+o2qPsXPeyb/gvr5Ardnd3v/Pud82dV/q6QeJP8GjKkfyNeHddg9Y4st77arX64ccf/f73v4cID1CBxMIdtizMWSMI7xzYxMmBzFAasqShWdBd4uP2GoBr167dPzi4fefOnzvsyajSneczsAC8Wk7vuSjuqm7UoI3COPzZ039+eig2HUDwWg+8dgxEEkIWqDqDEJ6deDYQKcTr8LGMzCbsWwJBRKphVord3d3vfue788V8M3HNbVOSEXyJxyYMqhxZG2TXxeSP3g9ufHH1cvlPT56cnp5G+JmFSDe9EqmIGVchakDeyuds2seZyTyOl4AHkPOdnQcPvr1344ZFfH0E6ExxRhRV8BrN1CG194nR0qwW9BbDqdwpZjjVIwoaqvYRYKj0yeHy5UvYmuVSFOw6goeOnq/Nrr3WKo9j1ZqWyAhGAFuvbd+9e/f2ndvb29ubHA2Zs82eJpy6Mthr/KXmrjc/ENyZ3J+E6Y2hrsDEbfAnJ8efHD5dLpdMM1UFCW2EToB8RqPN0rj9ZyUo37y2de3u3Tt3bt/1GOcV+l+tqR+AM+iqd5uou/rQn8GgK9halcsTDn9/uVwdnxwf//JfVqsVD6gFE9iyX26RdHPtlkZYSgHAErSdxfyb3/zm7dt/s7W1vWlkV4/zFWpy1firt9qoTVfx6CpyOvPsX1aAcHJ8cnh4uFqtmFnkkpkrr+CxDDvuGu6kHu2++ebBwf3d67vxKLDuNeqw1z3OVfHeK4Zn6sCEUcG2WGYtpvuL4tA1oytNOGT/6lenJycnn356CkDEc4OEFwJ7+AdAFbu71/f29m7d2u9UpoYnVw3sFXrRkRufuupUfEFrjVwdBF3ZC2LsiKrAelSl3TvM/Ic//OHs7Ozk5P+enZ3lYigzMWxtbb99Y+/69et7e3tXmhKV1oMEb4XNvF2DpgBUjSX5EP62Mah5/U2hzSsYtNFsJ8C0Rnx8pUmMmkmKrlarFy/Onj9//tvf/na5XNKd/3rnwTsPGgUdCnh+0cF87SZ1ta2gaBR2JE/AuwsCE8ZfwQWahpT55JW2TNMQqQ6qNexfhKQ6Mf/0pz/lO7dbKFwmgaxbLVyaEFy7105lJhFyzyqvJKxHwGVSrNKdXXR8mejZ5FnP4LXeL2sl2jYDiqmaYE0Tvjnxe/fuzba3m02VMnCIND53I6qmUc1nSjQBWise6WiNYi39IZEh6JtyhLLmuHZV9TRnIvF6amqngGZPhgzkAiZE+wbJpIrPzy/48OnTJpM1BEAKk6b369gmH6+6GXpBU4doItA11KgtaNPojV2o1yK5GW8PfOtXgE+17q7jo6NnRAN/5Stf+ev/8Fdf//rXd3enm0omUeYr/Nhffl0BORT68oqoEuXVDS5s7ZWNnNoI4UrnFxfPT391dnZ2enp6cXER6yBdD8fd3es3b+6/9dZb8/l8I+VY49qfc00z1Y6u9ac3RxUdmmn/cG1yveUJg7Sgftw8Pz8/Pjk+PX3+4uw3sdRHPZImanXZTMG+duNrt27t3/jaXhJxZbmno6/knzUXWwvSYClSK25c4Yw6gIdepcSb4G/DY5PnCQDOzl4cPj08++zXICLL46XlsV6Trjuw/GJV1fmXF/fv379586bfs2nDnBhZj32ok0/mX5EuUoQejJgNmPJi3aP/ycG/ysSom0FC082Li4ufPzs6OTlZLpeAwFKuEcaNnA0lWxgdjQ0gYZBqrIwQArCzmO/v79+6ub9YLCpTYOFPDuwqkitY2AjDH13hl4IxtBbLKCZhgze6ITQl0HqmQoCen58/Ozo6Ojq6uDi3u5ZmCSmJTe359AQREc+GtqJFGSQQJfKikk2ejSrMvPPvv3z//v2b+zfTrVYoVcvjwoF0SlyVCx3FmxiU4fb6yHsG1cFr90wPN63li4vznx/9/Ojo6PKLL2SSmDIJKSuRwnbrkA9zKLPPZWrQ9gXaQit7wOrQO/Odb33rW9/4L9+oGjSpARGzqnS2UEOVdW5sMCKsffEnUKWZ/BXX6enzJz958vLlS1X1FQheWeS0GFtCZ3X3WIo5+KKY5stiupaI6opMz3GZANz4z1978ODBYrFoeUKfgmX9xW+/gkEbsXnCkbU7V3iM4v+K7qxWy398/Pizz36TrwwE9X3ABoheurcimRtXaJBnEiWf4GSQ1Wvd58XmGYQ23bt3r+1n2ui101w2lUr6Ofu+KDEpg1IkhH0jU/ZuigmPnh09fXp4fn6eKzU2XsoKUQjIdkBlyZVn4c/iVkxoxzrNXL9xOdb5eHvrjTfe+OCDDyp4b2SQm6F/bgtLu2pHA/5N0L0mgA0S6Rm0XC4f//jxixdnceNKBhGR2L567eaWYRoEoJ/0aK95Md+wRpQAHmw7kACggSG6WCwODg5u7u9vcM9XaRCF9+3jvaicYN15rcfWVzDIGz09ff74x48vLi4A9FseNzNLWZNB1KHqAIqDSMLq6mDK/pmOr6Q2ly+qqsMw/Le//e8H9w4azYRalNow9+AimUxaxCsVa9KR2/Kq0Pe4vcYz4MmTJ89+8YtCrU4MPKew2h0SU6QEk4yk850oWnmtk0EEjHmmi/VRS/q5CMaM8vr16++/957PeRBitdhVCzNcI7qAux+nZ4/UsQxTEXZQdH5+/tGPPn7x4oWq5GxwQQ+NhWXJoDjxhe2Ui6G0HBPWRCTSlpo7BCkTs+olgG4e0rkZGsfJaVLVxWLx8H8+XMznyEmFcCydEoW+ELKy8cqSGLCBy0hccxnYEqHly1UObxPuCMfydj91Bc2LDTSrs/CqI2EGYFMtmOx+S2VhSUZZ4u9QLQS2A1QEwM7O3BffrYWF6YIzBdkQ2uGK53WNWzViUl2ulo++/2i5XKLUQNOOTIQiYqbEakstxRb2JINIbXkU5wrGXGmPbAgZJdcVMOl3y0Ly/M3lWJ9VEkrTMJ84Qu0WW1MutfBV7dO3+ue7y5RTAf3d73//6PuPVqsl+c4aSiKnjdTRZgUvky3/t+zUj09TmjBFNcc5W31suyL8RCHKw3B8N81yufz7//X3v/vd79aGWWq36zqbVW2DHu0fs5ps7GktjdByufqHH/zgjy//qLEsNVdC2+4dKqXV2oCtb23jL1LPq+UZlUrPRAqDc7N0ZVY04SqtfpKJEuHi4vyjH320XC2nbGj+qTXXfdW7+ahBxsq9CMqT0cvl8tH3H33++YWI5BkYuTbQ9rvVrQGq+SFsIltTtYAmFwnDViSWJasEMCnn+o/c/7O+oc46U4UgVGno9GK1XD569Gi5XPYimVgdHGK1vFt4qCV8d0ii6JuwXK3MnAVj2TuWg9dRR49gYhE086BKNVMloE1Lw/fca9jWZJ10YAqocrrpZ2RYkQAUi7EZ2u78L1qtlo8ePfr88/PKlLoDeO3qgc9/ty4pC+SE8/PzR99/9PLly/SheS5FwWYQkc2419XubaRxpd1pH0O0fQwASGEnvqgqg9HtAnEzti0yOQoiUoIyUZyhkZdt0lwtlx9/9BEZpqjz28ZNayq5XpmncFXFLJxzH/3wRy9Xf6y8HmjI0AwA0WDrEicupfQ2ilzqeGknGZF6WFwpKkd0qdoJQxOZNlQKh1/QqY1wcpiGxoJGIrx4cfbkyZP1Nifkls/Ni657Hvv+8PDwsxcv1llsM+vWRJtij73y651edeUzTCozbh5RMAqUZ4PtpFcdY3NGxKDEqcLKUKaBZmzbHdqPeZA2tl8cPXt+ejrhjmqBmG5uVpsfy3XVoYBQHP/yl08PnyLO74PFYoCq2lqvcpnDFekPb/SKDw2qJJ1c/SQT1VFVBlsK3JxixIe2/WCC9iJQ6jCrEqL98QLsx9IN7tmZ/vHx4+VyOZGSa3QN+Vro539NnOZqtfrZz35GsRLOVDt3E0a/1K3QoC4di3NrbPd4t0esrSVXEEFE2OM7AdFA4ExG1NYMeZ1ogLRtjxZIqCorsfp+USJqG/YNgFiVxM4bEugXX3zx+PHjwh7TIMkAoxO8OlxXL2aG98OPP1q+XNnhlVHbU8VIZPu8eojlmalJ4qwL2z2vY/BAea7MyGz5w8DMEWUrQCSxtb1qR9TSNFfJUnDHuCCSu+3HtSCgk7wSPvvss2fPnrW/C+iU9xqUhsdsPvjw6WGNP3PxYI58EkOPl7a6su2P7i9XpWyHSlo7jgrf9MJ22EoXCnpQBLYzUbrWc9QM2DlDMqqVckQYHnl5A/aGuK89PDy06JGyJOQA07kYNbCpnRKtVsunh/88EA/E0QsZPtr+2BybBXuqo51t1vsZCtJtpKNvs40f5pkveGYCD75OkcrG4Xq5JKk75mEiCe9U1SBIPaPoQIqIbLnkxcXF4x//GBQ1HXRtBkpXvrTf//Tkie10HscxZ2JUDZvrTrHkVAviaqSS4p1koFouS/dlHNk2/ChBMJop+k876ETJjpKFxQm2J3qwmDsxi5RFkpUAQCqx9wgqlyFJefHrs+enzwGN0zO7ALlX0XYdnxx/+umnNEQXwyw5q6o0wE5wycsLOHYOCakhDhHleYl+PlnQ7D9gUX/G9rt2WpMMrla9LoHq3aoEXC6bAmWeDRqbEYnoyZMn5+clvHY3EcoySU0IAA4/+aSBURwYpKWGV0liP/CttNLTHF4vM7/UJQGVPd0A2zG/REqkdi6inT4QN4nIj5AzjTBtyvOk1eq4QhAdiAEWOy3DXBwx+dFhY+44U8Ly5erZs6OOhZG71KSMfFETjk9OVqs/QuPssHIsj/q2d/LN3d6bbXGiyBNINY7osfMa1N8gZtsCh/YT3AQrnNNpqE2iVV9SPnX/Uy1RZ0K/rlP+LkesF/WaOvNL7Jm69vhj7S2Xq6dPn5psiwV1dfjCL53NZgapWYGwr7rTZXoie4WX2jjXpzUOJwzAUyUZ9dJ0x2S1TpOI5L4FirMw86AuWPBZKl7G988vzn9+dGQG1ZG9hkLHx79cLv+/siprFKFaO86XEYhzPBKnS17aVMPxxVro9mQ0r+L+SkeCdBhERDU7GwbWmKrLYwZrpBCPDQlSE1fIE9nUkA84enbUIdHkCh6d/Mux1vSvBPf5mW2XUwQ1Odqr9LoqeK24Z+SVLbTxiHSFIiWMowBkx1dmKXNUyd0L1p4hgB/22icc4eDayKwr1ZGBL87PjwyJJl6rGNrxyfFqtWImUmYvALIhZh9JiOrY7acFkba9uDl7wxgMNEnZbFbgAbMQyI9pkIx789gYSz1aME7M5Afx+AL9DZYfR12lrDJCSe5svPKb4+NjoAt2Jn8eHh5WfcmcK1WDqK3+Sl02SiZHLayTRJlzAwrGpm85lMrYDFX4nP5ovPAT4jTP/kIjCAZAZZ6kqnRV2u6ID3CcKc4vly9fnL3oyon+Mgg4PT19+XIVMS6SNZE65MYJrsgdWqyqY0bYSR5EGWTxkZNqft1nt9rJs65B9kdh9rQqmNdEbtXOq21TXwN2ppe0oz4J4JNPPuk1p0XVx8fH6TRblWf0//7AQJB51o7RXkvNxnL8Y3XKG7V7ctOMI3IQ0ZhBHcAzRVffWX/Z74jmUXTrWFjY5xFtHMLWziFSwovffHZ+cR4ZmbMGhOVydfr/Ts1DEClIBaPIZZFfqFU4xzykzjggInZOq/HOUQk6qV4nUJLC4MlwygWAUB8ugOLlPO6CgGwxFSo9yEQyhcrW/bpw0iKOT46zn+AQXrx4kTcA+LKuiVeMRLQ5nYghM5LOqvNGEebYs5HJk8FysjMiRxHBCBKCHUQIAH7y+ERFs3UpR20nFjYbDIBnxH9+ArZKQtJ6evo8JZpx0Mnx/4Hk+fmceUGG4wz1gmHQlrGPqsLOktI4KiKQiJllHHWU/CFVHS8l0heL4DJA4RSy/VscZ5V2A51kSnLBGjUFro4jPgAS/jGqSxM3d3Z2dn5+UaeqV6vl2dlZfdi/KuR5Hk1NHimk6jqqXsOKpakvDg5O8ETq4cVKZEl21LglbDqa9O0ANCOl7vSdzWZZu0SEHhmJ+JKPPINXAIniKwXeNBPW0+e/qkHlr399FosuOs/o+Q3Zrv8WYRANFHBhg7RgbRgGK/INQwisnAOJQC6jqtkBtUUZXcmiqFLnsCYHu6U2orr52NTpZxFwpyP5n3mkVKuSEuHs12f1zumnz52zExQzhBRHfrMA0qYmteWkTbU7T7o9Foe4V12bqN5MR2Do4y772ghXVgiYRUfyVRCggWNWgDRiVq0g2tkp217+MtfsJ+ygDOn09LQG0L/77W+pLSrxBIIpAMGgnAReEgUgtovFqLLsUMNSfAkCQ3IFK1GS6px3LhtIj83iiHydXWVt8wHBzDijwqcE8j9eco+WI1ZLm6zM7RP2Whxfrzit34svzn/ykyfLPyzPz8+f/OTJ6uVLNLrF9qsbd2owXSWan6U73q47YXrioeqVEF4fBvBvwZvfB2giLLAAAAAASUVORK5CYII="

ALPHA_THRESHOLD = 0.002
MAX_ALPHA = 0.99
LOGO_VALUE = 255

FAST_MATCH_THRESHOLD = 0.50
MIN_MATCH_THRESHOLD = 0.44
EDGE_MATCH_THRESHOLD = 0.30
MIN_BRIGHTNESS_LIFT = 8.0
EDGE_BRIGHTNESS_LIFT = 25.0
SEARCH_MARGIN = 180

_ALPHA_MAPS: dict[int, list[float]] = {}
_ALPHA_SAMPLED: dict[int, tuple[float, float, list[tuple[int, int, float]]]] = {}


def _js_round(x: float) -> int:
    return int(math.floor(x + 0.5))


def calculate_alpha_map(rgba_bytes: bytes, width: int, height: int) -> list[float]:
    total = width * height
    alpha_map = [0.0] * total
    for i in range(total):
        idx = i * 4
        r = rgba_bytes[idx]
        g = rgba_bytes[idx + 1]
        b = rgba_bytes[idx + 2]
        alpha_map[i] = max(r, g, b) / 255.0
    return alpha_map


def detect_watermark_config(w: int, h: int) -> dict[str, int]:
    if w > 1024 and h > 1024:
        return {"logoSize": 96, "marginRight": 64, "marginBottom": 64}
    return {"logoSize": 48, "marginRight": 32, "marginBottom": 32}


def calculate_watermark_position(w: int, h: int, cfg: dict[str, int]) -> dict[str, int]:
    logo_size = cfg["logoSize"]
    return {
        "x": w - cfg["marginRight"] - logo_size,
        "y": h - cfg["marginBottom"] - logo_size,
        "width": logo_size,
        "height": logo_size,
    }


def _build_alpha_map_from_b64(b64_png: str, size: int) -> list[float]:
    raw = base64.b64decode(b64_png)
    with Image.open(io.BytesIO(raw)) as img:
        img = img.convert("RGBA")
        if img.size != (size, size):
            img = img.resize((size, size), Image.Resampling.BILINEAR)
        return calculate_alpha_map(img.tobytes(), size, size)


def get_alpha_map(size: int) -> list[float]:
    if not HAS_PILLOW:
        raise RuntimeError("Pillow is not installed")
    if size not in _ALPHA_MAPS:
        if size == 48:
            _ALPHA_MAPS[48] = _build_alpha_map_from_b64(WM_48_B64, 48)
        elif size == 96:
            _ALPHA_MAPS[96] = _build_alpha_map_from_b64(WM_96_B64, 96)
        else:
            raise ValueError(f"Unsupported watermark size: {size}")
    return _ALPHA_MAPS[size]


def remove_watermark(
    img: "Image.Image",
    alpha_map: list[float],
    pos: dict[str, int],
    gain: float = 1.0,
) -> "Image.Image":
    rgba = img.convert("RGBA")
    width, height = rgba.size
    pixels = bytearray(rgba.tobytes())

    pos_x = pos["x"]
    pos_y = pos["y"]
    pos_w = pos["width"]
    pos_h = pos["height"]
    g = max(0.0, min(1.0, float(gain)))

    for row in range(pos_h):
        py = pos_y + row
        if py < 0 or py >= height:
            continue
        for col in range(pos_w):
            px = pos_x + col
            if px < 0 or px >= width:
                continue
            a = alpha_map[row * pos_w + col] * g
            if a < ALPHA_THRESHOLD:
                continue
            if a > MAX_ALPHA:
                a = MAX_ALPHA
            inv = 1.0 / (1.0 - a)
            img_idx = (py * width + px) * 4
            for c in range(3):
                wm = pixels[img_idx + c]
                orig = (wm - a * LOGO_VALUE) * inv
                val = _js_round(orig)
                if val < 0:
                    val = 0
                elif val > 255:
                    val = 255
                pixels[img_idx + c] = val

    return Image.frombytes("RGBA", (width, height), bytes(pixels))


def _resolve_output_format(mime_type: str, options: dict[str, Any] | None) -> tuple[str, str]:
    opts = options or {}
    req = str(opts.get("format") or "").strip().lower()
    if req in ("jpeg", "jpg", "image/jpeg"):
        return "JPEG", "image/jpeg"
    if req in ("webp", "image/webp"):
        return "WEBP", "image/webp"
    if req in ("png", "image/png"):
        return "PNG", "image/png"

    m = (mime_type or "").split(";")[0].strip().lower()
    if m in ("image/jpeg", "image/jpg"):
        return "JPEG", "image/jpeg"
    if m == "image/webp":
        return "WEBP", "image/webp"
    return "PNG", "image/png"


def _get_sampled_alpha(size: int, step: int = 2) -> tuple[float, float, list[tuple[int, int, float]]]:
    key = size * 10 + step
    if key in _ALPHA_SAMPLED:
        return _ALPHA_SAMPLED[key]
    amap = get_alpha_map(size)
    pts: list[tuple[int, int, float]] = []
    s_a = 0.0
    s_aa = 0.0
    for r in range(0, size, step):
        row_off = r * size
        for c in range(0, size, step):
            a = amap[row_off + c]
            pts.append((r, c, a))
            s_a += a
            s_aa += a * a
    n = float(len(pts))
    var_a = max(0.0, n * s_aa - s_a * s_a)
    data = (s_a, var_a, pts)
    _ALPHA_SAMPLED[key] = data
    return data


def _corr_at(
    luma: list[float],
    w: int,
    h: int,
    x0: int,
    y0: int,
    size: int,
    step: int = 2,
) -> float:
    if x0 < 0 or y0 < 0 or x0 + size > w or y0 + size > h:
        return -1.0
    s_a, var_a, pts = _get_sampled_alpha(size, step)
    if var_a <= 1e-9:
        return -1.0
    s_b = 0.0
    s_bb = 0.0
    s_ab = 0.0
    for r, c, a in pts:
        b = luma[(y0 + r) * w + (x0 + c)]
        s_b += b
        s_bb += b * b
        s_ab += a * b
    n = float(len(pts))
    var_b = n * s_bb - s_b * s_b
    if var_b <= 1e-6:
        return 0.0
    return (n * s_ab - s_a * s_b) / math.sqrt(var_a * var_b)


def _extract_luma_roi(rgb: "Image.Image", rx: int, ry: int, rw: int, rh: int) -> list[float]:
    crop = rgb.crop((rx, ry, rx + rw, ry + rh))
    raw = crop.tobytes()
    out = [0.0] * (rw * rh)
    for i in range(rw * rh):
        idx = i * 3
        out[i] = 0.299 * raw[idx] + 0.587 * raw[idx + 1] + 0.114 * raw[idx + 2]
    return out


def _verify_brightness_lift(
    luma: list[float],
    w: int,
    x0: int,
    y0: int,
    size: int,
) -> float:
    amap = get_alpha_map(size)
    in_sum = 0.0
    in_cnt = 0
    out_sum = 0.0
    out_cnt = 0
    for r in range(size):
        row_off = r * size
        img_row = (y0 + r) * w
        for c in range(size):
            a = amap[row_off + c]
            val = luma[img_row + x0 + c]
            if a >= 0.35:
                in_sum += val
                in_cnt += 1
            elif a < 0.02:
                out_sum += val
                out_cnt += 1
    if in_cnt == 0 or out_cnt == 0:
        return 0.0
    return (in_sum / in_cnt) - (out_sum / out_cnt)


def _estimate_alpha_gain(
    luma: list[float],
    w: int,
    x0: int,
    y0: int,
    size: int,
) -> float:
    amap = get_alpha_map(size)
    bg_samples: list[float] = []
    for r in range(size):
        row_off = r * size
        img_row = (y0 + r) * w
        for c in range(size):
            if amap[row_off + c] < 0.02:
                bg_samples.append(luma[img_row + x0 + c])
    if not bg_samples:
        return 1.0
    bg_samples.sort()
    bg_med = bg_samples[len(bg_samples) // 2]
    if 255.0 - bg_med < 8.0:
        return 1.0

    gains: list[float] = []
    for r in range(size):
        row_off = r * size
        img_row = (y0 + r) * w
        for c in range(size):
            a = amap[row_off + c]
            if a < 0.35:
                continue
            wm_l = luma[img_row + x0 + c]
            if wm_l < bg_med - 15.0:
                continue
            denom = a * (255.0 - bg_med)
            if denom < 5.0:
                continue
            g = (wm_l - bg_med) / denom
            if 0.25 <= g <= 1.25:
                gains.append(g)
    if len(gains) < 12:
        return 1.0
    gains.sort()
    est = gains[len(gains) // 2]
    return max(0.35, min(1.0, est))


def _fit_forward_error(
    luma: list[float],
    w: int,
    x0: int,
    y0: int,
    size: int,
) -> tuple[float, float]:
    amap = get_alpha_map(size)
    gain = _estimate_alpha_gain(luma, w, x0, y0, size)
    outer: list[float] = []
    for r in range(size):
        row_off = r * size
        img_row = (y0 + r) * w
        for c in range(size):
            if amap[row_off + c] < 0.02:
                outer.append(luma[img_row + x0 + c])
    if not outer:
        return 999.0, gain
    outer.sort()
    bg = outer[int(len(outer) * 0.65)]

    err = 0.0
    cnt = 0
    for r in range(size):
        row_off = r * size
        img_row = (y0 + r) * w
        for c in range(size):
            a = amap[row_off + c]
            if a < 0.05:
                continue
            wm = luma[img_row + x0 + c]
            if wm < bg - 25.0:
                continue
            ae = a * gain
            if ae > MAX_ALPHA:
                ae = MAX_ALPHA
            pred = bg * (1.0 - ae) + 255.0 * ae
            err += abs(wm - pred)
            cnt += 1
    if cnt == 0:
        return 999.0, gain
    return err / cnt, gain


def _detect_best_position(rgb: "Image.Image") -> tuple[dict[str, int] | None, float, float]:
    w, h = rgb.size
    if w < 48 or h < 48:
        return None, 0.0, 1.0

    roi_w = min(w, SEARCH_MARGIN)
    roi_h = min(h, SEARCH_MARGIN)
    rx = w - roi_w
    ry = h - roi_h
    luma = _extract_luma_roi(rgb, rx, ry, roi_w, roi_h)

    primary_cfg = detect_watermark_config(w, h)
    primary_sz = primary_cfg["logoSize"]
    std_candidates = [
        (primary_sz, w - primary_cfg["marginRight"] - primary_sz - rx, h - primary_cfg["marginBottom"] - primary_sz - ry),
    ]
    for sz, mx, my in ((48, 32, 32), (48, 96, 96), (48, 64, 64), (96, 64, 64)):
        if sz == primary_sz and mx == primary_cfg["marginRight"] and my == primary_cfg["marginBottom"]:
            continue
        cx, cy = w - mx - sz - rx, h - my - sz - ry
        if cx >= 0 and cy >= 0 and cx + sz <= roi_w and cy + sz <= roi_h:
            std_candidates.append((sz, cx, cy))

    best_pos: dict[str, int] | None = None
    best_score = -1.0

    for sz, cx, cy in std_candidates:
        sc = _corr_at(luma, roi_w, roi_h, cx, cy, sz, step=2)
        if sc >= EDGE_MATCH_THRESHOLD:
            lift = _verify_brightness_lift(luma, roi_w, cx, cy, sz)
            if (sc >= FAST_MATCH_THRESHOLD and lift >= MIN_BRIGHTNESS_LIFT) or (
                sc >= EDGE_MATCH_THRESHOLD and lift >= EDGE_BRIGHTNESS_LIFT
            ):
                best_rx, best_ry = cx, cy
                best_err, best_gain = _fit_forward_error(luma, roi_w, cx, cy, sz)
                for dy in range(-3, 4):
                    ny = cy + dy
                    if ny < 0 or ny + sz > roi_h:
                        continue
                    for dx in range(-3, 4):
                        nx = cx + dx
                        if nx < 0 or nx + sz > roi_w:
                            continue
                        if dx == 0 and dy == 0:
                            continue
                        err, g = _fit_forward_error(luma, roi_w, nx, ny, sz)
                        if err < best_err:
                            best_err = err
                            best_gain = g
                            best_rx = nx
                            best_ry = ny
                return {"x": rx + best_rx, "y": ry + best_ry, "width": sz, "height": sz}, sc, best_gain
        if sc > best_score:
            best_score = sc
            best_pos = {"x": rx + cx, "y": ry + cy, "width": sz, "height": sz}

    sizes = (48, 96) if (roi_w >= 96 and roi_h >= 96) else (48,)
    coarse_step = 6
    top_sz = 48
    top_cx = 0
    top_cy = 0
    top_sc = -1.0

    for sz in sizes:
        max_x = roi_w - sz
        max_y = roi_h - sz
        for cy in range(0, max_y + 1, coarse_step):
            for cx in range(0, max_x + 1, coarse_step):
                sc = _corr_at(luma, roi_w, roi_h, cx, cy, sz, step=4)
                if sc > top_sc:
                    top_sc = sc
                    top_sz = sz
                    top_cx = cx
                    top_cy = cy

    if top_sc > -1.0:
        best_rx = top_cx
        best_ry = top_cy
        best_r_sc = _corr_at(luma, roi_w, roi_h, top_cx, top_cy, top_sz, step=2)
        for dy in range(-4, 5):
            ny = top_cy + dy
            if ny < 0 or ny + top_sz > roi_h:
                continue
            for dx in range(-4, 5):
                nx = top_cx + dx
                if nx < 0 or nx + top_sz > roi_w:
                    continue
                sc = _corr_at(luma, roi_w, roi_h, nx, ny, top_sz, step=2)
                if sc > best_r_sc:
                    best_r_sc = sc
                    best_rx = nx
                    best_ry = ny
        if best_r_sc > best_score:
            best_score = best_r_sc
            best_pos = {"x": rx + best_rx, "y": ry + best_ry, "width": top_sz, "height": top_sz}

    if best_pos is None or best_score < EDGE_MATCH_THRESHOLD:
        return None, max(0.0, best_score), 1.0

    lx = best_pos["x"] - rx
    ly = best_pos["y"] - ry
    lsz = best_pos["width"]
    best_lift = _verify_brightness_lift(luma, roi_w, lx, ly, lsz)
    accepted = (best_score >= MIN_MATCH_THRESHOLD and best_lift >= MIN_BRIGHTNESS_LIFT) or (
        best_score >= EDGE_MATCH_THRESHOLD and best_lift >= EDGE_BRIGHTNESS_LIFT
    )
    if not accepted:
        log.info(
            "[watermark] Bo qua ung vien wm-%d tai (%d, %d): score=%.3f lift=%.1f",
            lsz, best_pos["x"], best_pos["y"], best_score, best_lift,
        )
        return None, max(0.0, best_score), 1.0

    gain = _estimate_alpha_gain(luma, roi_w, lx, ly, lsz)
    return best_pos, best_score, gain


def remove_gemini_watermark_bytes(
    data: bytes,
    mime_type: str = "image/png",
    options: dict[str, Any] | None = None,
) -> tuple[bytes, str]:
    if not HAS_PILLOW or not data:
        return data, mime_type

    t0 = time.perf_counter()
    try:
        with Image.open(io.BytesIO(data)) as img:
            img.load()
            rgb = img.convert("RGB")
            pos, score, gain = _detect_best_position(rgb)
            if pos is None:
                elapsed_ms = (time.perf_counter() - t0) * 1000.0
                log.info("[watermark] Khong tim thay logo ro rang (score=%.3f, %.1f ms) -> giu nguyen", score, elapsed_ms)
                return data, mime_type
            alpha_map = get_alpha_map(pos["width"])
            cleaned = remove_watermark(img, alpha_map, pos, gain=gain)
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            log.info(
                "[watermark] Da xoa wm-%d tai (%d, %d) score=%.3f gain=%.2f (%.1f ms)",
                pos["width"], pos["x"], pos["y"], score, gain, elapsed_ms,
            )
    except Exception as e:
        log.warning("[watermark] Failed to process image: %s", e)
        return data, mime_type

    save_fmt, out_mime = _resolve_output_format(mime_type, options)
    buf = io.BytesIO()
    if save_fmt == "JPEG":
        cleaned.convert("RGB").save(buf, format="JPEG", quality=95)
    elif save_fmt == "WEBP":
        cleaned.save(buf, format="WEBP", quality=95)
    else:
        cleaned.save(buf, format="PNG")
    return buf.getvalue(), out_mime


def detect_gemini_watermark_sync(data: bytes) -> dict[str, Any]:
    if not HAS_PILLOW or not data:
        return {"match_found": False, "score": 0.0}
    try:
        with Image.open(io.BytesIO(data)) as img:
            img.load()
            w, h = img.size
            rgb = img.convert("RGB")
    except Exception as e:
        log.warning("[watermark] Failed to read image for detect: %s", e)
        return {"match_found": False, "score": 0.0}

    pos, score, gain = _detect_best_position(rgb)
    if pos is None:
        return {"match_found": False, "score": round(score, 4), "width": w, "height": h}
    return {
        "match_found": True,
        "score": round(score, 4),
        "gain": round(gain, 4),
        "name": f"wm-{pos['width']}",
        "x": pos["x"],
        "y": pos["y"],
        "size": pos["width"],
        "width": w,
        "height": h,
    }


remove_watermark_sync = remove_gemini_watermark_bytes

__version__ = "1.1.0"

_SUPPORTED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff", ".tif"}
_EXT_TO_MIME = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".bmp": "image/bmp",
    ".tiff": "image/tiff",
    ".tif": "image/tiff",
}
_MIME_TO_EXT = {
    "image/png": ".png",
    "image/jpeg": ".jpg",
    "image/webp": ".webp",
}


def _collect_input_files(paths: list[str], recursive: bool) -> list["Path"]:
    from pathlib import Path

    files: list[Path] = []
    for raw in paths:
        p = Path(raw)
        if not p.exists():
            log.warning("Path not found: %s", p)
            continue
        if p.is_file():
            files.append(p)
        elif p.is_dir():
            iterator = p.rglob("*") if recursive else p.iterdir()
            for child in sorted(iterator):
                if child.is_file() and child.suffix.lower() in _SUPPORTED_EXTENSIONS:
                    files.append(child)
    return files


def _resolve_output_path(
    src: "Path",
    output: str | None,
    in_place: bool,
    single_file: bool,
    out_mime: str,
    fmt_override: str | None,
) -> "Path":
    from pathlib import Path

    target_ext = _MIME_TO_EXT.get(out_mime, src.suffix or ".png")
    if in_place:
        return src.with_suffix(target_ext) if fmt_override else src
    if output:
        out = Path(output)
        if single_file and out.suffix:
            return out
        return out / f"{src.stem}{target_ext}"
    return src.with_name(f"{src.stem}_clean{target_ext}")


def main(argv: list[str] | None = None) -> int:
    """Command-line interface for gemini-unwatermark."""
    import argparse
    import json
    import sys

    parser = argparse.ArgumentParser(
        prog="gemini-unwatermark",
        description=(
            "Detect and remove Google Gemini image watermarks using inverse "
            "alpha compositing. Fast, lossless, zero AI."
        ),
    )
    parser.add_argument(
        "inputs",
        nargs="+",
        help="Input image file(s) or directory(ies).",
    )
    parser.add_argument(
        "-o",
        "--output",
        default=None,
        help="Output file path (single input) or output directory (batch).",
    )
    parser.add_argument(
        "--in-place",
        action="store_true",
        help="Overwrite input files in place.",
    )
    parser.add_argument(
        "-r",
        "--recursive",
        action="store_true",
        help="Recursively scan input directories for images.",
    )
    parser.add_argument(
        "-f",
        "--format",
        choices=("png", "jpeg", "webp"),
        default=None,
        help="Force output image format.",
    )
    parser.add_argument(
        "--detect",
        action="store_true",
        help="Detect watermark only without modifying or writing images.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print detection results as JSON (use with --detect).",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Enable verbose debug logging.",
    )
    parser.add_argument(
        "-q",
        "--quiet",
        action="store_true",
        help="Suppress non-error output.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    args = parser.parse_args(argv)

    if not HAS_PILLOW:
        print("Error: Pillow is required. Install with: pip install Pillow", file=sys.stderr)
        return 1

    if args.verbose:
        logging.basicConfig(level=logging.INFO, format="%(message)s")
    elif not args.quiet:
        logging.basicConfig(level=logging.WARNING, format="%(message)s")

    files = _collect_input_files(args.inputs, recursive=args.recursive)
    if not files:
        print("Error: No valid input image files found.", file=sys.stderr)
        return 1

    if args.detect:
        results = []
        matched = 0
        for src in files:
            info = detect_gemini_watermark_sync(src.read_bytes())
            info["file"] = str(src)
            results.append(info)
            if info.get("match_found"):
                matched += 1
            if not args.json and not args.quiet:
                if info.get("match_found"):
                    print(
                        f"[FOUND] {src} -> {info['name']} at ({info['x']}, {info['y']}) "
                        f"score={info['score']:.4f} gain={info['gain']:.4f}"
                    )
                else:
                    print(f"[NONE]  {src} (score={info.get('score', 0.0):.4f})")
        if args.json:
            payload = results[0] if len(results) == 1 else results
            print(json.dumps(payload, indent=2))
        return 0 if matched > 0 else 2

    options = {"format": args.format} if args.format else None
    single_file = len(files) == 1
    processed = 0
    errors = 0

    for src in files:
        try:
            raw = src.read_bytes()
            in_mime = _EXT_TO_MIME.get(src.suffix.lower(), "image/png")
            cleaned, out_mime = remove_gemini_watermark_bytes(
                raw,
                mime_type=in_mime,
                options=options,
            )
            dst = _resolve_output_path(
                src,
                output=args.output,
                in_place=args.in_place,
                single_file=single_file,
                out_mime=out_mime,
                fmt_override=args.format,
            )
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(cleaned)
            processed += 1
            if not args.quiet:
                status = "unchanged" if cleaned == raw else "cleaned"
                print(f"[{status.upper()}] {src} -> {dst}")
        except Exception as exc:
            errors += 1
            print(f"[ERROR] {src}: {exc}", file=sys.stderr)

    if not args.quiet and not single_file:
        print(f"Done: {processed} processed, {errors} failed.")

    return 1 if errors and processed == 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
