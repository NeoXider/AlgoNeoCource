using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;

namespace Lessons.M2.Y5
{
    public class ClickerGame : MonoBehaviour, IPointerDownHandler
    {
        public float score = 0;
        public int clickPower = 1;
        public int penaltyAmount = 5;
        public TMP_Text textScore;

        public AudioClip clickClip;
        public ParticleSystem clickFxPrefab;

        private AudioSource clickAudioSource;

        private void Awake()
        {
            clickAudioSource = GetComponent<AudioSource>();
        }

        void Start()
        {
            UpgradeClickPower(2); // Стартовое усиление: клик +2
            Debug.Log("Старт. Сила клика: " + clickPower);
        }

        void Update()
        {
            UpdateScore();
            UpdateScale();
            UpdateScoreText();
        }

        public void OnPointerDown(PointerEventData eventData)
        {
            score += clickPower;
            Debug.Log("Счёт: " + score);
            PlayClickFeedback();
        }

        void UpdateScore()
        {
            score -= penaltyAmount * Time.deltaTime;
        }

        void UpdateScale()
        {
            transform.localScale = Vector3.one * (1 + score / 100f);
        }

        void UpdateScoreText()
        {
            textScore.text = ((int)score).ToString();
        }

        void UpgradeClickPower(int bonus)
        {
            clickPower += bonus;
            Debug.Log("Усиление куплено! Сила клика: " + clickPower);
        }

        private void PlayClickFeedback()
        {
            clickAudioSource.PlayOneShot(clickClip);

            ParticleSystem fx = Instantiate(clickFxPrefab, transform.position, Quaternion.identity);
            fx.Play();
            Destroy(fx.gameObject, 1f);
        }
    }
}

